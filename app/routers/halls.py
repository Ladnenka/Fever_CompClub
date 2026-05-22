from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class HallCreate(BaseModel):
    category: str
    computer_count: int
    id_tariff: Optional[int] = None


class HallUpdate(BaseModel):
    category: Optional[str] = None
    computer_count: Optional[int] = None
    id_tariff: Optional[int] = None


@router.get("/")
async def list_halls(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("""
        SELECT 
            h.id_hall, h.category, h.computer_count, h.id_tariff,
            t.name AS tariff_name, t.price AS tariff_price,
            COUNT(c.id_computer) FILTER (WHERE c.status = 'free') AS free_pcs,
            COUNT(c.id_computer) FILTER (WHERE c.status = 'busy') AS busy_pcs,
            COUNT(c.id_computer) AS total_pcs
        FROM hall h
        LEFT JOIN tariff t ON t.id_tariff = h.id_tariff
        LEFT JOIN computer c ON c.id_hall = h.id_hall
        GROUP BY h.id_hall, h.category, h.computer_count, h.id_tariff, t.name, t.price
        ORDER BY h.id_hall
    """))
    return [dict(r) for r in result.mappings().all()]


@router.post("/", status_code=201)
async def create_hall(data: HallCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("INSERT INTO hall (category, computer_count, id_tariff) VALUES (:cat, :count, :tariff) RETURNING *"),
        {"cat": data.category, "count": data.computer_count, "tariff": data.id_tariff}
    )
    await db.commit()
    row = result.mappings().first()
    return {"id_hall": row.id_hall, "category": row.category, "computer_count": row.computer_count, "id_tariff": row.id_tariff}


@router.patch("/{hall_id}")
async def update_hall(hall_id: int, data: HallUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = hall_id
    result = await db.execute(
        text(f"UPDATE hall SET {set_clause} WHERE id_hall = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Зал не найден")
    return {"id_hall": row.id_hall, "category": row.category, "computer_count": row.computer_count, "id_tariff": row.id_tariff}


@router.delete("/{hall_id}", status_code=204)
async def delete_hall(hall_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM hall WHERE id_hall = :id RETURNING id_hall"), {"id": hall_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Зал не найден")