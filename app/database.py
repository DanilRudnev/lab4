"""
database.py - Контекст базы данных
Аналог TodoContext.cs из ASP.NET Core
Использует SQLite (in-memory) аналогично UseInMemoryDatabase в C#
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL базы данных - используем SQLite файл (для постоянного хранения)
# Для in-memory можно заменить на: "sqlite:///:memory:"
SQLALCHEMY_DATABASE_URL = "sqlite:///./todo.db"

# Создаём движок базы данных
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # необходимо для SQLite
)

# Создаём фабрику сессий (аналог DbContext)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей (аналог DbContext)
Base = declarative_base()


def get_db():
    """Dependency для получения сессии БД (аналог Dependency Injection в C#)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
