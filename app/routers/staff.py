from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class StaffCreate(BaseModel):
    full_name: str
    category: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    shift_start: Optional[str] = None
    shift_end: Optional[str] = None


class StaffUpdate(BaseModel):
    full_name: Optional[str] = None
    category: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    shift_start: Optional[str] = None
    shift_end: Optional[str] = None


def _row(r) -> dict:
    return {
        "id_staff":    r.id_staff,
        "full_name":   r.full_name,
        "category":    r.category,
        "phone":       r.phone,
        "address":     r.address,
        "shift_start": str(r.shift_start) if r.shift_start else None,
        "shift_end":   str(r.shift_end) if r.shift_end else None,
    }


@router.get("/")
async def list_staff(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM staff ORDER BY id_staff"))
    return [_row(r) for r in result.mappings().all()]


@router.get("/{staff_id}")
async def get_staff(staff_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM staff WHERE id_staff = :id"), {"id": staff_id})
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return _row(row)


@router.post("/", status_code=201)
async def create_staff(data: StaffCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""INSERT INTO staff (full_name, category, phone, address, shift_start, shift_end) 
                VALUES (:name, :cat, :phone, :addr, :start, :end) RETURNING *"""),
        {"name": data.full_name, "cat": data.category, "phone": data.phone,
         "addr": data.address, "start": data.shift_start, "end": data.shift_end}
    )
    await db.commit()
    return _row(result.mappings().first())


@router.patch("/{staff_id}")
async def update_staff(staff_id: int, data: StaffUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = staff_id
    result = await db.execute(
        text(f"UPDATE staff SET {set_clause} WHERE id_staff = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return _row(row)


@router.delete("/{staff_id}", status_code=204)
async def delete_staff(staff_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM staff WHERE id_staff = :id RETURNING id_staff"), {"id": staff_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Сотрудник не найден")