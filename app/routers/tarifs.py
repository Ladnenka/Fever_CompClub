from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from decimal import Decimal
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.models import Tariff

router = APIRouter()


class TariffCreate(BaseModel):
    name: str
    price: Decimal


class TariffUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[Decimal] = None


def _row(t: Tariff) -> dict:
    return {"id_tariff": t.id_tariff, "name": t.name, "price": float(t.price)}


@router.get("/")
async def list_tariffs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tariff).order_by(Tariff.price))
    return [_row(t) for t in result.scalars().all()]


@router.post("/", status_code=201)
async def create_tariff(data: TariffCreate, db: AsyncSession = Depends(get_db)):
    t = Tariff(name=data.name, price=data.price)
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return _row(t)


@router.patch("/{tariff_id}")
async def update_tariff(tariff_id: int, data: TariffUpdate, db: AsyncSession = Depends(get_db)):
    t = await db.get(Tariff, tariff_id)
    if not t:
        raise HTTPException(status_code=404, detail="Тариф не найден")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(t, field, value)
    await db.commit()
    await db.refresh(t)
    return _row(t)


@router.delete("/{tariff_id}", status_code=204)
async def delete_tariff(tariff_id: int, db: AsyncSession = Depends(get_db)):
    t = await db.get(Tariff, tariff_id)
    if not t:
        raise HTTPException(status_code=404, detail="Тариф не найден")
    await db.delete(t)
    await db.commit()
