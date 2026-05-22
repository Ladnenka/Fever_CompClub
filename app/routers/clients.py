from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class ClientCreate(BaseModel):
    full_name: str
    phone: Optional[str] = None
    age: Optional[int] = None


class ClientUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    age: Optional[int] = None


def _row(r) -> dict:
    return {
        "id_client":   r.id_client,
        "full_name":   r.full_name,
        "phone":       r.phone,
        "age":         r.age,
        "visit_count": r.visit_count,
    }


@router.get("/")
async def list_clients(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM client ORDER BY id_client"))
    return [_row(r) for r in result.mappings().all()]


@router.get("/{client_id}")
async def get_client(client_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT * FROM client WHERE id_client = :id"), {"id": client_id})
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return _row(row)


@router.post("/", status_code=201)
async def create_client(data: ClientCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("INSERT INTO client (full_name, phone, age, visit_count) VALUES (:name, :phone, :age, 0) RETURNING *"),
        {"name": data.full_name, "phone": data.phone, "age": data.age}
    )
    await db.commit()
    return _row(result.mappings().first())


@router.patch("/{client_id}")
async def update_client(client_id: int, data: ClientUpdate, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = client_id
    result = await db.execute(
        text(f"UPDATE client SET {set_clause} WHERE id_client = :id RETURNING *"),
        updates
    )
    await db.commit()
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return _row(row)


@router.delete("/{client_id}", status_code=204)
async def delete_client(client_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("DELETE FROM client WHERE id_client = :id RETURNING id_client"), {"id": client_id})
    await db.commit()
    if not result.mappings().first():
        raise HTTPException(status_code=404, detail="Клиент не найден")