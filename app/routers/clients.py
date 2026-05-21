from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.models import Client

router = APIRouter()


class ClientCreate(BaseModel):
    full_name: str
    phone: Optional[str] = None
    age: Optional[int] = None


class ClientUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    age: Optional[int] = None


def _row(c: Client) -> dict:
    return {
        "id_client":   c.id_client,
        "full_name":   c.full_name,
        "phone":       c.phone,
        "age":         c.age,
        "visit_count": c.visit_count,
    }


@router.get("/")
async def list_clients(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Client).order_by(Client.id_client))
    return [_row(c) for c in result.scalars().all()]


@router.get("/{client_id}")
async def get_client(client_id: int, db: AsyncSession = Depends(get_db)):
    c = await db.get(Client, client_id)
    if not c:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return _row(c)


@router.post("/", status_code=201)
async def create_client(data: ClientCreate, db: AsyncSession = Depends(get_db)):
    c = Client(full_name=data.full_name, phone=data.phone, age=data.age, visit_count=0)
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return _row(c)


@router.patch("/{client_id}")
async def update_client(client_id: int, data: ClientUpdate, db: AsyncSession = Depends(get_db)):
    c = await db.get(Client, client_id)
    if not c:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(c, field, value)
    await db.commit()
    await db.refresh(c)
    return _row(c)


@router.delete("/{client_id}", status_code=204)
async def delete_client(client_id: int, db: AsyncSession = Depends(get_db)):
    c = await db.get(Client, client_id)
    if not c:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    await db.delete(c)
    await db.commit()
