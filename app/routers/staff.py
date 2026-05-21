from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.models import Staff

router = APIRouter()


class StaffCreate(BaseModel):
    full_name: str
    category: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    shift_start: Optional[str] = None   # "HH:MM"
    shift_end: Optional[str] = None


class StaffUpdate(BaseModel):
    full_name: Optional[str] = None
    category: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    shift_start: Optional[str] = None
    shift_end: Optional[str] = None


def _row(s: Staff) -> dict:
    return {
        "id_staff":    s.id_staff,
        "full_name":   s.full_name,
        "category":    s.category,
        "phone":       s.phone,
        "address":     s.address,
        "shift_start": str(s.shift_start) if s.shift_start else None,
        "shift_end":   str(s.shift_end)   if s.shift_end   else None,
    }


@router.get("/")
async def list_staff(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Staff).order_by(Staff.id_staff))
    return [_row(s) for s in result.scalars().all()]


@router.get("/{staff_id}")
async def get_staff(staff_id: int, db: AsyncSession = Depends(get_db)):
    s = await db.get(Staff, staff_id)
    if not s:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return _row(s)


@router.post("/", status_code=201)
async def create_staff(data: StaffCreate, db: AsyncSession = Depends(get_db)):
    s = Staff(**data.model_dump())
    db.add(s)
    await db.commit()
    await db.refresh(s)
    return _row(s)


@router.patch("/{staff_id}")
async def update_staff(staff_id: int, data: StaffUpdate, db: AsyncSession = Depends(get_db)):
    s = await db.get(Staff, staff_id)
    if not s:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(s, field, value)
    await db.commit()
    await db.refresh(s)
    return _row(s)


@router.delete("/{staff_id}", status_code=204)
async def delete_staff(staff_id: int, db: AsyncSession = Depends(get_db)):
    s = await db.get(Staff, staff_id)
    if not s:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    await db.delete(s)
    await db.commit()
