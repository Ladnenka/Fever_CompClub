from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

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


@router.get("/")
async def list_computers(
    hall_id: Optional[int] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = "SELECT c.*, h.category AS hall_category FROM computer c LEFT JOIN hall h ON h.id_hall = c.id_hall"
    params = {}
    conditions = []
    if hall_id:
        conditions.append("c.id_hall = :hall_id")
        params["hall_id"] = hall_id
    if status:
        conditions.append("c.status = :status")
        params["status"] = status
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY c.id_computer"
    result = await db.execute(text(query), params)
    return [dict(r) for r in result.mappings().all()]


@router.post("/", status_code=201)
async def create_computer(data: ComputerCreate, db: AsyncSession = Depends(get_db)):
    if data.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    result = await db.execute(
        text("INSERT INTO computer (network_name, id_hall, status) VALUES (:name, :hall, :status) RETURNING *"),
        {"name": data.network_name, "hall": data.id_hall, "status": data.status}
    )
    await db.commit()
    row = result.mappings().first()
    return {"id_computer": row.id_computer, "network_name": row.network_name, "status": row.status, "id_hall": row.id_hall}


@router.patch("/{computer_id}/status")
async def update_status(computer_id: int, body: StatusUpdate, db: AsyncSession = Depends(get_db)):
    if body.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    result = await db.execute(
        text("UPDATE computer SET status = :status WHERE id_computer = :id RETURNING *"),
        {"status": body.status, "id": computer_id}
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Компьютер не найден")
    return {"id_computer": row.id_computer, "status": row.status}


@router.patch("/{computer_id}")
async def update_computer(computer_id: int, data: ComputerUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    if "status" in updates and updates["status"] not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {VALID_STATUSES}")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = computer_id
    result = await db.execute(
        text(f"UPDATE computer SET {set_clause} WHERE id_computer = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Компьютер не найден")
    return {"id_computer": row.id_computer, "network_name": row.network_name, "status": row.status, "id_hall": row.id_hall}


@router.delete("/{computer_id}", status_code=204)
async def delete_computer(computer_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM computer WHERE id_computer = :id RETURNING id_computer"), {"id": computer_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Компьютер не найден")