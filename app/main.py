from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path

from app.database import close_engine
from app.routers import clients, staff, tarifs, halls, computers, session, orders, products, analytics

BASE_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_engine()


app = FastAPI(
    title="Fever Club Admin API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.include_router(clients.router,   prefix="/api/clients",    tags=["Клиенты"])
app.include_router(staff.router,     prefix="/api/staff",      tags=["Персонал"])
app.include_router(tarifs.router,    prefix="/api/tariffs",    tags=["Тарифы"])
app.include_router(halls.router,     prefix="/api/halls",      tags=["Залы"])
app.include_router(computers.router, prefix="/api/computers",  tags=["Компьютеры"])
app.include_router(session.router,   prefix="/api/sessions",   tags=["Сеансы"])
app.include_router(orders.router,    prefix="/api/orders",     tags=["Заказы"])
app.include_router(products.router,  prefix="/api/products",   tags=["Продукты"])
app.include_router(analytics.router, prefix="/api/analytics",  tags=["Аналитика"])

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/", include_in_schema=False)
async def root():
    return FileResponse(str(BASE_DIR / "static" / "index.html"))
