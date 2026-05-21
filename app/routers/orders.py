from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.models import Order, OrderItem, Product, Client

router = APIRouter()


class OrderCreate(BaseModel):
    id_client: int
    product_ids: List[int]


def _row(o: Order) -> dict:
    return {
        "id_order":      o.id_order,
        "order_time":    o.order_time.isoformat() if o.order_time else None,
        "total_price":   float(o.total_price) if o.total_price else 0,
        "product_count": o.product_count,
        "id_client":     o.id_client,
        "client_name":   o.client.full_name if o.client else None,
    }


@router.get("/stats/today")
async def today_stats(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import text
    row = await db.execute(text("""
        SELECT COUNT(*) AS order_count,
               COALESCE(SUM(total_price), 0) AS revenue,
               COALESCE(ROUND(AVG(total_price)::numeric, 2), 0) AS avg_check
        FROM orders WHERE DATE(order_time) = CURRENT_DATE
    """))
    return dict(row.mappings().one())


@router.get("/")
async def list_orders(limit: int = 50, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.client))
        .order_by(Order.order_time.desc())
        .limit(limit)
    )
    return [_row(o) for o in result.scalars().all()]


@router.get("/{order_id}")
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.client), selectinload(Order.items).selectinload(OrderItem.product))
        .where(Order.id_order == order_id)
    )
    o = result.scalar_one_or_none()
    if not o:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    data = _row(o)
    data["items"] = [
        {"id_product": i.id_product, "name": i.product.name,
         "price": float(i.product.price), "category": i.product.category}
        for i in o.items
    ]
    return data


@router.post("/", status_code=201)
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db)):
    # Проверяем существование клиента
    client = await db.get(Client, data.id_client)
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    # Уникальные ID продуктов (PK order_items не допускает дубли)
    unique_ids = list(set(data.product_ids))
    result = await db.execute(
        select(Product).where(Product.id_product.in_(unique_ids))
    )
    products_map = {p.id_product: p for p in result.scalars().all()}

    missing = [pid for pid in unique_ids if pid not in products_map]
    if missing:
        raise HTTPException(status_code=404, detail=f"Продукты не найдены: {missing}")

    # total считаем по оригинальному списку (с повторами), product_count = кол-во строк
    total = sum(float(products_map[pid].price) for pid in data.product_ids)
    product_count = len(data.product_ids)

    order = Order(
        order_time=datetime.now(),
        total_price=total,
        product_count=product_count,
        id_client=data.id_client,
    )
    db.add(order)
    await db.flush()  # получаем id_order до коммита

    for pid in unique_ids:
        db.add(OrderItem(id_order=order.id_order, id_product=pid))

    await db.commit()
    await db.refresh(order)
    return _row(order)
