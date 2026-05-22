from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class TariffCreate(BaseModel):
    name: str
    price: Decimal


class TariffUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[Decimal] = None


def _row(r) -> dict:
    return {"id_tariff": r.id_tariff, "name": r.name, "price": float(r.price)}


@router.get("/")
async def list_tariffs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM tariff ORDER BY price"))
    return [_row(r) for r in result.mappings().all()]


@router.post("/", status_code=201)
async def create_tariff(data: TariffCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("INSERT INTO tariff (name, price) VALUES (:name, :price) RETURNING *"),
        {"name": data.name, "price": data.price}
    )
    await db.commit()
    return _row(result.mappings().first())


@router.patch("/{tariff_id}")
async def update_tariff(tariff_id: int, data: TariffUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = tariff_id
    result = await db.execute(
        text(f"UPDATE tariff SET {set_clause} WHERE id_tariff = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Тариф не найден")
    return _row(row)


@router.delete("/{tariff_id}", status_code=204)
async def delete_tariff(tariff_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM tariff WHERE id_tariff = :id RETURNING id_tariff"), {"id": tariff_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Тариф не найден")