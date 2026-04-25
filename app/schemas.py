"""
schemas.py - Схемы для валидации данных и DTO
Аналог TodoItemDTO.cs из ASP.NET Core
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


# ============================================================
# DTO (Data Transfer Object) - для скрытия секретного поля
# ============================================================
class TodoItemDTO(BaseModel):
    """
    DTO без поля Secret. Используется для передачи данных клиенту.
    Аналог public class TodoItemDTO в C#
    """
    id: int
    name: str
    isComplete: bool

    class Config:
        from_attributes = True


class TodoItemCreate(BaseModel):
    """Схема для создания нового элемента (без ID)"""
    name: str
    isComplete: bool = False


# ============================================================
# Схема для WeatherForecast (Задача 1)
# ============================================================
class WeatherForecast(BaseModel):
    """Модель прогноза погоды (аналог WeatherForecast.cs)"""
    date: datetime
    temperatureC: int
    temperatureF: int
    summary: Optional[str] = None
