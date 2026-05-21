# 🎮 Fever Club — Admin Panel

Веб-приложение для управления компьютерным клубом. FastAPI + PostgreSQL + SQLAlchemy (async).

---

## 📁 Структура проекта

```
fever_club/
│
├── app/                        # Весь Python-код приложения
│   ├── __init__.py
│   ├── main.py                 # Точка входа FastAPI, регистрация роутеров
│   ├── database.py             # Подключение к БД, движок SQLAlchemy
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py           # ORM-модели всех таблиц
│   │
│   └── routers/                # Маршруты (CRUD + аналитика)
│       ├── __init__.py
│       ├── clients.py          # /api/clients
│       ├── staff.py            # /api/staff
│       ├── tarifs.py           # /api/tariffs
│       ├── halls.py            # /api/halls
│       ├── computers.py        # /api/computers
│       ├── session.py          # /api/sessions
│       ├── orders.py           # /api/orders
│       ├── products.py         # /api/products
│       └── analytics.py        # /api/analytics
│
├── static/
│   └── index.html              # Фронтенд (SPA на чистом JS)
│
├── scripts/
│   └── init_db.sql             # SQL-скрипт создания таблиц и тестовых данных
│
├── .env.example                # Шаблон конфигурации (скопируй в .env)
├── .env                        # Твои настройки (НЕ коммитить в git!)
├── requirements.txt            # Зависимости Python
├── run.py                      # Запуск сервера (uvicorn)
│
├── setup.bat                   # 🪟 Установка (Windows)
├── create_db.bat               # 🪟 Создание БД (Windows)
└── start.bat                   # 🪟 Запуск сервера (Windows)
```

## 🌐 API Endpoints

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/clients` | Список клиентов |
| POST | `/api/clients` | Добавить клиента |
| PATCH | `/api/clients/{id}` | Обновить клиента |
| DELETE | `/api/clients/{id}` | Удалить клиента |
| GET | `/api/halls` | Залы с тарифами и статусом ПК |
| GET | `/api/computers?hall_id=1&status=free` | Компьютеры с фильтрами |
| POST | `/api/sessions` | Открыть сеанс |
| PATCH | `/api/sessions/{id}/end` | Закрыть сеанс |
| GET | `/api/analytics/top-clients?date_from=2024-01-01&date_to=2024-12-31&limit=10` | Аналитика: топ клиентов |
| GET | `/api/analytics/hall-load?target_date=2024-06-15` | Аналитика: загруженность залов |

📖 Полная документация Swagger: **http://localhost:8000/api/docs**

---

## 🛠 Технологии

| Компонент | Технология |
|-----------|-----------|
| Backend | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 (async) |
| БД | PostgreSQL + asyncpg |
| Валидация | Pydantic v2 |
| Сервер | Uvicorn |
| Фронтенд | Vanilla JS + CSS (без фреймворков) |

