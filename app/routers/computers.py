from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.models import Computer

router = APIRouter()

VALID_STATUSES = ("free", "busy", "repair")


class ComputerCreate(BaseModel):
    network_name: str
    id_hall: int
    status: str = "free"


class ComputerUpdate(BaseModel):
    network_name: Optional[str] = None
    id_hall: Optional[int] = None
    status: Optional[str] = None


class StatusUpdate(BaseModel):
    status: str


def _row(c: Computer) -> dict:
    return {
        "id_computer":  c.id_computer,
        "network_name": c.network_name,
        "status":       c.status,
        "id_hall":      c.id_hall,
        "hall_category": c.hall.category if c.hall else None,
    }


@router.get("/")
async def list_computers(
    hall_id: Optional[int] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    q = select(Computer).options(selectinload(Computer.hall)).order_by(Computer.id_computer)
    if hall_id:
        q = q.where(Computer.id_hall == hall_id)
    if status:
        q = q.where(Computer.status == status)
    result = await db.execute(q)
    return [_row(c) for c in result.scalars().all()]


@router.post("/", status_code=201)
async def create_computer(data: ComputerCreate, db: AsyncSession = Depends(get_db)):
    if data.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    c = Computer(network_name=data.network_name, id_hall=data.id_hall, status=data.status)
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return {"id_computer": c.id_computer, "network_name": c.network_name,
            "status": c.status, "id_hall": c.id_hall}


@router.patch("/{computer_id}/status")
async def update_status(computer_id: int, body: StatusUpdate, db: AsyncSession = Depends(get_db)):
    if body.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    c = await db.get(Computer, computer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Компьютер не найден")
    c.status = body.status
    await db.commit()
    await db.refresh(c)
    return {"id_computer": c.id_computer, "status": c.status}


@router.patch("/{computer_id}")
async def update_computer(computer_id: int, data: ComputerUpdate, db: AsyncSession = Depends(get_db)):
    c = await db.get(Computer, computer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Компьютер не найден")
    updates = data.model_dump(exclude_none=True)
    if "status" in updates and updates["status"] not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    for field, value in updates.items():
        setattr(c, field, value)
    await db.commit()
    await db.refresh(c)
    return {"id_computer": c.id_computer, "network_name": c.network_name,
            "status": c.status, "id_hall": c.id_hall}


@router.delete("/{computer_id}", status_code=204)
async def delete_computer(computer_id: int, db: AsyncSession = Depends(get_db)):
    c = await db.get(Computer, computer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Компьютер не найден")
    await db.delete(c)
    await db.commit()
