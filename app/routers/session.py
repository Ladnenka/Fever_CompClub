from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


class SessionCreate(BaseModel):
    id_client: int
    id_computer: int
    id_tariff: int
    start_time: Optional[datetime] = None


class SessionEnd(BaseModel):
    end_time: Optional[datetime] = None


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
    return dict(row.mappings().one())


@router.get("/")
async def list_sessions(status: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    query = """
        SELECT 
            s.*,
            c.full_name AS client_name,
            comp.network_name,
            t.name AS tariff_name
        FROM session s
        LEFT JOIN client c ON c.id_client = s.id_client
        LEFT JOIN computer comp ON comp.id_computer = s.id_computer
        LEFT JOIN tariff t ON t.id_tariff = s.id_tariff
    """
    params = {}
    if status:
        query += " WHERE s.status = :status"
        params["status"] = status
    query += " ORDER BY s.start_time DESC"
    if not status:
        query += " LIMIT 100"
    
    result = await db.execute(text(query), params)
    return [dict(r) for r in result.mappings().all()]


@router.post("/", status_code=201)
async def start_session(data: SessionCreate, db: AsyncSession = Depends(get_db)):
    start = data.start_time or datetime.now()
    
    # Проверяем, нет ли активного сеанса у клиента
    check = await db.execute(text("SELECT id_session FROM session WHERE id_client = :client AND status = 'active'"), {"client": data.id_client})
    if check.mappings().first():
        raise HTTPException(status_code=409, detail="У клиента уже есть активный сеанс")
    
    # Создаём сеанс
    result = await db.execute(
        text("INSERT INTO session (status, start_time, id_client, id_computer, id_tariff) VALUES ('active', :start, :client, :comp, :tariff) RETURNING *"),
        {"start": start, "client": data.id_client, "comp": data.id_computer, "tariff": data.id_tariff}
    )
    session = result.mappings().first()
    
    # Меняем статус компьютера
    await db.execute(text("UPDATE computer SET status = 'busy' WHERE id_computer = :id"), {"id": data.id_computer})
    
    # Увеличиваем счётчик посещений клиента
    await db.execute(text("UPDATE client SET visit_count = COALESCE(visit_count, 0) + 1 WHERE id_client = :id"), {"id": data.id_client})
    
    await db.commit()
    return {"id_session": session.id_session, "status": session.status,
            "start_time": session.start_time.isoformat(), "id_client": session.id_client,
            "id_computer": session.id_computer, "id_tariff": session.id_tariff}


@router.patch("/{session_id}/end")
async def end_session(session_id: int, data: SessionEnd = SessionEnd(), db: AsyncSession = Depends(get_db)):
    end = data.end_time or datetime.now()
    
    result = await db.execute(text("SELECT id_computer, status FROM session WHERE id_session = :id"), {"id": session_id})
    session = result.mappings().first()
    if not session:
        raise HTTPException(status_code=404, detail="Сеанс не найден")
    
    await db.execute(
        text("UPDATE session SET status = 'done', end_time = :end WHERE id_session = :id"),
        {"end": end, "id": session_id}
    )
    
    if session.status == "active":
        await db.execute(text("UPDATE computer SET status = 'free' WHERE id_computer = :id"), {"id": session.id_computer})
    
    await db.commit()
    return {"id_session": session_id, "status": "done", "end_time": end.isoformat()}


@router.delete("/{session_id}", status_code=204)
async def delete_session(session_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT id_computer, status FROM session WHERE id_session = :id"), {"id": session_id})
    session = result.mappings().first()
    if not session:
        raise HTTPException(status_code=404, detail="Сеанс не найден")
    
    if session.status == "active":
        await db.execute(text("UPDATE computer SET status = 'free' WHERE id_computer = :id"), {"id": session.id_computer})
    
    await db.execute(text("DELETE FROM session WHERE id_session = :id"), {"id": session_id})
    await db.commit()