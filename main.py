"""
TodoApi - REST-сервис на Python (FastAPI)
Аналог ASP.NET Core Web API для практической работы №4
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from typing import List
import random
from datetime import datetime, timedelta

from app.database import engine, Base, get_db, SessionLocal
from app.models import TodoItem
from app.schemas import (
    TodoItemDTO,
    TodoItemCreate,
    WeatherForecast
)

# Создаём таблицы в базе данных при старте приложения
Base.metadata.create_all(bind=engine)

# Создаём экземпляр приложения FastAPI (аналог WebApplication в ASP.NET Core)
app = FastAPI(
    title="TodoApi",
    description="REST-сервис для управления списком дел",
    version="1.0.0"
)

# Настройка CORS для возможности обращения с клиентского приложения
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# ЗАДАЧА 1: WeatherForecast - базовое тестовое приложение
# ============================================================
SUMMARIES = [
    "Freezing", "Bracing", "Chilly", "Cool", "Mild",
    "Warm", "Balmy", "Hot", "Sweltering", "Scorching"
]


@app.get("/WeatherForecast", response_model=List[WeatherForecast], tags=["WeatherForecast"])
def get_weather_forecast():
    """
    Возвращает прогноз погоды на 5 дней (аналог стандартного WeatherForecastController)
    """
    forecasts = []
    for index in range(1, 6):
        temperature_c = random.randint(-20, 55)
        forecast = WeatherForecast(
            date=datetime.now() + timedelta(days=index),
            temperatureC=temperature_c,
            temperatureF=32 + int(temperature_c / 0.5556),
            summary=random.choice(SUMMARIES)
        )
        forecasts.append(forecast)
    return forecasts


# ============================================================
# ЗАДАЧА 2 и 3: CRUD-методы для TodoItems с использованием DTO
# ============================================================

def item_to_dto(todo_item: TodoItem) -> TodoItemDTO:
    """
    Преобразует объект модели TodoItem в DTO,
    исключая секретное поле Secret (аналог private static TodoItemDTO ItemToDTO)
    """
    return TodoItemDTO(
        id=todo_item.id,
        name=todo_item.name,
        isComplete=todo_item.is_complete
    )


# GET: /api/TodoItems - получение всех элементов задач
@app.get("/api/TodoItems", response_model=List[TodoItemDTO], tags=["TodoItems"])
def get_todo_items():
    """Возвращает все элементы списка дел (без поля Secret)"""
    db: Session = SessionLocal()
    try:
        items = db.query(TodoItem).all()
        return [item_to_dto(item) for item in items]
    finally:
        db.close()


# GET: /api/TodoItems/{id} - получение объекта по идентификатору
@app.get("/api/TodoItems/{item_id}", response_model=TodoItemDTO, tags=["TodoItems"])
def get_todo_item(item_id: int):
    """Возвращает один элемент списка дел по его ID"""
    db: Session = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")
        return item_to_dto(todo_item)
    finally:
        db.close()


# POST: /api/TodoItems - добавление нового элемента
@app.post("/api/TodoItems", response_model=TodoItemDTO, status_code=status.HTTP_201_CREATED, tags=["TodoItems"])
def create_todo_item(todo_dto: TodoItemCreate, response: Response):
    """
    Создаёт новый элемент списка дел.
    Принимает DTO без поля Secret (защита от избыточной публикации)
    """
    db: Session = SessionLocal()
    try:
        new_item = TodoItem(
            name=todo_dto.name,
            is_complete=todo_dto.isComplete,
            secret="hidden_secret_value"  # секретное поле задаётся только сервером
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        # Добавляем заголовок Location, как в ASP.NET Core CreatedAtAction
        response.headers["Location"] = f"/api/TodoItems/{new_item.id}"
        return item_to_dto(new_item)
    finally:
        db.close()


# PUT: /api/TodoItems/{id} - обновление существующего элемента
@app.put("/api/TodoItems/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["TodoItems"])
def update_todo_item(item_id: int, todo_dto: TodoItemDTO):
    """
    Обновляет существующий элемент списка дел.
    Возвращает 204 No Content при успехе, 400 Bad Request если ID не совпадают
    """
    if item_id != todo_dto.id:
        raise HTTPException(status_code=400, detail="ID mismatch")

    db: Session = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")

        # Обновляем только разрешённые поля (Secret остаётся неизменным)
        todo_item.name = todo_dto.name
        todo_item.is_complete = todo_dto.isComplete
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    finally:
        db.close()


# DELETE: /api/TodoItems/{id} - удаление элемента
@app.delete("/api/TodoItems/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["TodoItems"])
def delete_todo_item(item_id: int):
    """Удаляет элемент списка дел по ID. Возвращает 204 No Content"""
    db: Session = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")
        db.delete(todo_item)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    finally:
        db.close()


# ============================================================
# ЗАДАЧА 5: Клиентское приложение (SPA на HTML/CSS/JS)
# ============================================================
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def read_index():
    """Возвращает главную страницу клиентского SPA-приложения"""
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)
