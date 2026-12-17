from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, users, tickets


# Создаём таблицы базы данных, если их ещё нет.
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Help Desk API",
    description="REST API for managing technical support tickets",
    version="1.0.0",
)


# Подключаем маршруты.
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tickets.router)


@app.get("/", tags=["General"])
def root():
    return {
        "message": "Welcome to Help Desk API",
        "docs": "/docs",
    }


@app.get("/health", tags=["General"])
def health_check():
    return {
        "status": "ok",
    }