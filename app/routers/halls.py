from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.models import Hall, Computer, Tariff

router = APIRouter()


class HallCreate(BaseModel):
    category: str
    computer_count: int
    id_tariff: Optional[int] = None


class HallUpdate(BaseModel):
    category: Optional[str] = None
    computer_count: Optional[int] = None
    id_tariff: Optional[int] = None


def _row(h: Hall, free=0, busy=0, total=0) -> dict:
    return {
        "id_hall":        h.id_hall,
        "category":       h.category,
        "computer_count": h.computer_count,
        "id_tariff":      h.id_tariff,
        "tariff_name":    h.tariff.name  if h.tariff else None,
        "tariff_price":   float(h.tariff.price) if h.tariff else None,
        "free_pcs":       free,
        "busy_pcs":       busy,
        "total_pcs":      total,
    }


@router.get("/")
async def list_halls(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Hall).options(selectinload(Hall.tariff), selectinload(Hall.computers))
        .order_by(Hall.id_hall)
    )
    halls = result.scalars().all()
    out = []
    for h in halls:
        pcs = h.computers
        out.append(_row(
            h,
            free=sum(1 for c in pcs if c.status == "free"),
            busy=sum(1 for c in pcs if c.status == "busy"),
            total=len(pcs),
        ))
    return out


@router.post("/", status_code=201)
async def create_hall(data: HallCreate, db: AsyncSession = Depends(get_db)):
    h = Hall(category=data.category, computer_count=data.computer_count, id_tariff=data.id_tariff)
    db.add(h)
    await db.commit()
    await db.refresh(h)
    # загружаем тариф для ответа
    await db.refresh(h)
    return {"id_hall": h.id_hall, "category": h.category,
            "computer_count": h.computer_count, "id_tariff": h.id_tariff}


@router.patch("/{hall_id}")
async def update_hall(hall_id: int, data: HallUpdate, db: AsyncSession = Depends(get_db)):
    h = await db.get(Hall, hall_id)
    if not h:
        raise HTTPException(status_code=404, detail="Зал не найден")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(h, field, value)
    await db.commit()
    await db.refresh(h)
    return {"id_hall": h.id_hall, "category": h.category,
            "computer_count": h.computer_count, "id_tariff": h.id_tariff}


@router.delete("/{hall_id}", status_code=204)
async def delete_hall(hall_id: int, db: AsyncSession = Depends(get_db)):
    h = await db.get(Hall, hall_id)
    if not h:
        raise HTTPException(status_code=404, detail="Зал не найден")
    await db.delete(h)
    await db.commit()
