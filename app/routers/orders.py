from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class OrderCreate(BaseModel):
    id_client: int
    product_ids: List[int]


@router.get("/stats/today")
async def today_stats(db: AsyncSession = Depends(get_db)):
    row = await db.execute(text("""
        SELECT COUNT(*) AS order_count,
               COALESCE(SUM(total_price), 0) AS revenue,
               COALESCE(ROUND(AVG(total_price)::numeric, 2), 0) AS avg_check
        FROM orders WHERE DATE(order_time) = CURRENT_DATE
    """))
    return dict(row.mappings().one())


@router.get("/")
async def list_orders(limit: int = 50, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("""
        SELECT o.*, c.full_name AS client_name
        FROM orders o
        LEFT JOIN client c ON c.id_client = o.id_client
        ORDER BY o.order_time DESC
        LIMIT :limit
    """), {"limit": limit})
    return [dict(r) for r in result.mappings().all()]


@router.get("/{order_id}")
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("""
        SELECT o.*, c.full_name AS client_name
        FROM orders o
        LEFT JOIN client c ON c.id_client = o.id_client
        WHERE o.id_order = :id
    """), {"id": order_id})
    order = result.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    items_result = await db.execute(text("""
        SELECT oi.id_product, p.name, p.price, p.category
        FROM order_items oi
        JOIN product p ON p.id_product = oi.id_product
        WHERE oi.id_order = :id
    """), {"id": order_id})
    
    data = dict(order)
    data["items"] = [dict(r) for r in items_result.mappings().all()]
    return data


@router.post("/", status_code=201)
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db)):
    # Проверяем клиента
    client_check = await db.execute(text("SELECT id_client FROM client WHERE id_client = :id"), {"id": data.id_client})
    if not client_check.mappings().first():
        raise HTTPException(status_code=404, detail="Клиент не найден")
    
    # Проверяем продукты
    unique_ids = list(set(data.product_ids))
    result = await db.execute(text("SELECT id_product, price FROM product WHERE id_product = ANY(:ids)"), {"ids": unique_ids})
    products = {r.id_product: r.price for r in result.mappings().all()}
    
    missing = [pid for pid in unique_ids if pid not in products]
    if missing:
        raise HTTPException(status_code=404, detail=f"Продукты не найдены: {missing}")
    
    # Считаем сумму
    total = sum(float(products[pid]) for pid in data.product_ids)
    product_count = len(data.product_ids)
    
    # Вставляем заказ
    order_result = await db.execute(
        text("INSERT INTO orders (order_time, total_price, product_count, id_client) VALUES (:time, :price, :count, :client) RETURNING *"),
        {"time": datetime.now(), "price": total, "count": product_count, "client": data.id_client}
    )
    order = order_result.mappings().first()
    
    # Вставляем позиции заказа
    for pid in unique_ids:
        await db.execute(
            text("INSERT INTO order_items (id_order, id_product) VALUES (:order_id, :product_id)"),
            {"order_id": order.id_order, "product_id": pid}
        )
    
    await db.commit()
    return {"id_order": order.id_order, "order_time": order.order_time.isoformat(),
            "total_price": float(order.total_price), "product_count": order.product_count,
            "id_client": order.id_client}


@router.delete("/{order_id}", status_code=204)
async def delete_order(order_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM orders WHERE id_order = :id RETURNING id_order"), {"id": order_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Заказ не найден")