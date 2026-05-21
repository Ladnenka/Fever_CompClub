from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()


@router.get("/top-clients")
async def top_clients(
    date_from: str = Query(..., description="Начало периода YYYY-MM-DD"),
    date_to:   str = Query(..., description="Конец периода YYYY-MM-DD"),
    limit:     int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Аналитика 1 — Топ клиентов по суммарным расходам за период.
    Суммирует транзакции по сеансам + суммы заказов.
    """
    result = await db.execute(text("""
        WITH session_spend AS (
            SELECT s.id_client, COALESCE(SUM(tr.amount), 0) AS sessions_total
            FROM session s
            LEFT JOIN transaction tr ON tr.id_session = s.id_session
            WHERE s.start_time BETWEEN :date_from::date AND (:date_to::date + INTERVAL '1 day')
            GROUP BY s.id_client
        ),
        order_spend AS (
            SELECT o.id_client, COALESCE(SUM(o.total_price), 0) AS orders_total
            FROM orders o
            WHERE o.order_time BETWEEN :date_from::date AND (:date_to::date + INTERVAL '1 day')
            GROUP BY o.id_client
        ),
        session_count AS (
            SELECT id_client, COUNT(*) AS total_sessions
            FROM session
            WHERE start_time BETWEEN :date_from::date AND (:date_to::date + INTERVAL '1 day')
            GROUP BY id_client
        )
        SELECT
            c.id_client,
            c.full_name,
            c.phone,
            COALESCE(sc.total_sessions, 0)                                      AS total_sessions,
            COALESCE(ss.sessions_total, 0)                                      AS sessions_total,
            COALESCE(os.orders_total,   0)                                      AS orders_total,
            COALESCE(ss.sessions_total, 0) + COALESCE(os.orders_total, 0)       AS grand_total
        FROM client c
        LEFT JOIN session_spend ss  ON ss.id_client = c.id_client
        LEFT JOIN order_spend   os  ON os.id_client = c.id_client
        LEFT JOIN session_count sc  ON sc.id_client = c.id_client
        WHERE COALESCE(ss.sessions_total, 0) + COALESCE(os.orders_total, 0) > 0
        ORDER BY grand_total DESC
        LIMIT :limit
    """), {"date_from": date_from, "date_to": date_to, "limit": limit})

    return [dict(r) for r in result.mappings().all()]


@router.get("/hall-load")
async def hall_load(
    target_date: str = Query(..., description="Дата YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    """
    Аналитика 2 — Загруженность залов за выбранный день.
    Выводит кол-во сеансов, среднюю длительность и выручку по каждому залу.
    """
    result = await db.execute(text("""
        SELECT
            h.id_hall,
            h.category                                                          AS hall_category,
            t.name                                                              AS tariff_name,
            t.price                                                             AS tariff_price,
            COUNT(s.id_session)                                                 AS session_count,
            ROUND(AVG(
                EXTRACT(EPOCH FROM (COALESCE(s.end_time, NOW()) - s.start_time)) / 3600
            )::numeric, 2)                                                      AS avg_hours,
            COALESCE(SUM(tr.amount), 0)                                         AS revenue
        FROM hall h
        LEFT JOIN tariff    t  ON t.id_tariff    = h.id_tariff
        LEFT JOIN computer  c  ON c.id_hall       = h.id_hall
        LEFT JOIN session   s  ON s.id_computer   = c.id_computer
                               AND DATE(s.start_time) = :target_date::date
        LEFT JOIN transaction tr ON tr.id_session = s.id_session
        GROUP BY h.id_hall, h.category, t.name, t.price
        ORDER BY session_count DESC
    """), {"target_date": target_date})

    return [dict(r) for r in result.mappings().all()]
