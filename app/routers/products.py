from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class ProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    price: Decimal


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[Decimal] = None


def _row(r) -> dict:
    return {
        "id_product": r.id_product,
        "name": r.name,
        "category": r.category,
        "price": float(r.price),
    }


@router.get("/")
async def list_products(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    if category:
        result = await db.execute(text("SELECT * FROM product WHERE category = :cat ORDER BY name"), {"cat": category})
    else:
        result = await db.execute(text("SELECT * FROM product ORDER BY category, name"))
    return [_row(r) for r in result.mappings().all()]


@router.post("/", status_code=201)
async def create_product(data: ProductCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("INSERT INTO product (name, category, price) VALUES (:name, :cat, :price) RETURNING *"),
        {"name": data.name, "cat": data.category, "price": data.price}
    )
    await db.commit()
    return _row(result.mappings().first())


@router.patch("/{product_id}")
async def update_product(product_id: int, data: ProductUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = product_id
    result = await db.execute(
        text(f"UPDATE product SET {set_clause} WHERE id_product = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    return _row(row)


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM product WHERE id_product = :id RETURNING id_product"), {"id": product_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Продукт не найден")