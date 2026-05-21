from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.models import Product

router = APIRouter()


class ProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    price: Decimal


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[Decimal] = None


def _row(p: Product) -> dict:
    return {
        "id_product": p.id_product,
        "name":       p.name,
        "category":   p.category,
        "price":      float(p.price),
    }


@router.get("/")
async def list_products(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = select(Product)
    if category:
        q = q.where(Product.category == category).order_by(Product.name)
    else:
        q = q.order_by(Product.category, Product.name)
    result = await db.execute(q)
    return [_row(p) for p in result.scalars().all()]


@router.post("/", status_code=201)
async def create_product(data: ProductCreate, db: AsyncSession = Depends(get_db)):
    p = Product(name=data.name, category=data.category, price=data.price)
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return _row(p)


@router.patch("/{product_id}")
async def update_product(product_id: int, data: ProductUpdate, db: AsyncSession = Depends(get_db)):
    p = await db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(p, field, value)
    await db.commit()
    await db.refresh(p)
    return _row(p)


@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    p = await db.get(Product, product_id)
    if not p:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    await db.delete(p)
    await db.commit()
