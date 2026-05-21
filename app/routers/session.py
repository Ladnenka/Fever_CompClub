from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.models import Session, Computer, Client

router = APIRouter()


class SessionCreate(BaseModel):
    id_client: int
    id_computer: int
    id_tariff: int
    start_time: Optional[datetime] = None


class SessionEnd(BaseModel):
    end_time: Optional[datetime] = None


def _row(s: Session) -> dict:
    return {
        "id_session":   s.id_session,
        "status":       s.status,
        "start_time":   s.start_time.isoformat() if s.start_time else None,
        "end_time":     s.end_time.isoformat()   if s.end_time   else None,
        "id_client":    s.id_client,
        "id_computer":  s.id_computer,
        "id_tariff":    s.id_tariff,
        "client_name":  s.client.full_name       if s.client   else None,
        "network_name": s.computer.network_name  if s.computer else None,
        "tariff_name":  s.tariff.name            if s.tariff   else None,
    }


@router.get("/stats/today")
async def today_stats(db: AsyncSession = Depends(get_db)):
    row = await db.execute(text("""
        SELECT
            COUNT(*) FILTER (WHERE status = 'active') AS active_count,
            COUNT(*) FILTER (WHERE DATE(start_time) = CURRENT_DATE) AS today_count,
            ROUND(AVG(EXTRACT(EPOCH FROM
                (COALESCE(end_time, NOW()) - start_time)) / 3600)::numeric, 1) AS avg_hours
        FROM session
    """))
    r = row.mappings().one()
    return dict(r)


@router.get("/")
async def list_sessions(status: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = (
        select(Session)
        .options(
            selectinload(Session.client),
            selectinload(Session.computer),
            selectinload(Session.tariff),
        )
        .order_by(Session.start_time.desc())
    )
    if status:
        q = q.where(Session.status == status)
    else:
        q = q.limit(100)
    result = await db.execute(q)
    return [_row(s) for s in result.scalars().all()]


@router.post("/", status_code=201)
async def start_session(data: SessionCreate, db: AsyncSession = Depends(get_db)):
    start = data.start_time or datetime.now()

    s = Session(
        status="active",
        start_time=start,
        id_client=data.id_client,
        id_computer=data.id_computer,
        id_tariff=data.id_tariff,
    )
    db.add(s)

    # Помечаем компьютер занятым
    computer = await db.get(Computer, data.id_computer)
    if computer:
        computer.status = "busy"

    # Увеличиваем счётчик визитов клиента
    client = await db.get(Client, data.id_client)
    if client:
        client.visit_count = (client.visit_count or 0) + 1

    await db.commit()
    await db.refresh(s)
    return {"id_session": s.id_session, "status": s.status,
            "start_time": s.start_time.isoformat(), "id_client": s.id_client,
            "id_computer": s.id_computer, "id_tariff": s.id_tariff}


@router.patch("/{session_id}/end")
async def end_session(session_id: int, data: SessionEnd = SessionEnd(), db: AsyncSession = Depends(get_db)):
    s = await db.get(Session, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Сеанс не найден")

    end = data.end_time or datetime.now()
    s.status = "done"
    s.end_time = end

    computer = await db.get(Computer, s.id_computer)
    if computer:
        computer.status = "free"

    await db.commit()
    await db.refresh(s)
    return {"id_session": s.id_session, "status": s.status,
            "end_time": s.end_time.isoformat()}
