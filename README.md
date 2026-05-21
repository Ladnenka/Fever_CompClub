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

---

## 🚀 Быстрый старт (Windows)

### Шаг 1 — Установи PostgreSQL

1. Скачай PostgreSQL: https://www.postgresql.org/download/windows/
2. Установи (запомни пароль пользователя `postgres`!)
3. После установки PostgreSQL должен быть запущен как служба Windows

> Проверить: Пуск → Службы → найди `postgresql-x64-16` → статус "Выполняется"

---

### Шаг 2 — Установи Python

1. Скачай Python 3.11+: https://www.python.org/downloads/
2. При установке **обязательно поставь галочку** ✅ `Add Python to PATH`

---

### Шаг 3 — Настрой проект

Скопируй папку `fever_club` куда удобно (например `C:\Projects\fever_club`).

Открой папку и запусти `setup.bat` — он:
- Проверит Python
- Создаст виртуальное окружение `venv/`
- Установит все зависимости из `requirements.txt`
- Создаст файл `.env` из шаблона

---

### Шаг 4 — Настрой подключение к БД

Открой файл `.env` в любом текстовом редакторе (Блокнот, VS Code) и замени `password` на свой пароль:

```env
DATABASE_URL=postgresql+asyncpg://postgres:МОЙ_ПАРОЛЬ@localhost:5432/fever_club
```

Например, если пароль `admin123`:
```env
DATABASE_URL=postgresql+asyncpg://postgres:admin123@localhost:5432/fever_club
```

---

### Шаг 5 — Создай базу данных

Убедись, что путь к `psql.exe` есть в PATH. Обычно это:
```
C:\Program Files\PostgreSQL\16\bin
```

Добавить в PATH: Пуск → "Переменные среды" → Path → Добавить путь выше.

Затем запусти `create_db.bat` — он создаст БД `fever_club` и заполнит тестовыми данными.

Или вручную через psql:
```sql
-- В psql от имени postgres:
CREATE DATABASE fever_club;
\c fever_club
\i scripts/init_db.sql
```

---

### Шаг 6 — Запусти сервер

Запусти `start.bat`.

Открой браузер: **http://localhost:8000**

---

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

---

## ❓ Частые проблемы

**`psql` не найден**
→ Добавь `C:\Program Files\PostgreSQL\16\bin` в переменную PATH

**`asyncpg` ошибка подключения**
→ Проверь `.env`: правильный пароль, хост `localhost`, порт `5432`
→ Убедись что служба PostgreSQL запущена

**`ModuleNotFoundError`**
→ Запускай через `start.bat`, а не двойным кликом по `run.py`

**Порт 8000 занят**
→ В `run.py` замени `port=8000` на `port=8001` и открывай `http://localhost:8001`
