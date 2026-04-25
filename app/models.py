"""
models.py - Модели данных (ORM)
Аналог класса TodoItem.cs из ASP.NET Core
"""
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base


class TodoItem(Base):
    """
    Модель элемента списка дел.
    Содержит секретное поле Secret, которое не должно передаваться клиенту
    (аналог public class TodoItem с полем public string Secret)
    """
    __tablename__ = "TodoItems"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    is_complete = Column(Boolean, default=False)
    secret = Column(String, nullable=True)  # Секретное поле, скрываемое через DTO
