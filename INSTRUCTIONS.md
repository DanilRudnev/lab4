# Практическая работа №4: REST-сервис на Python (FastAPI)

## Содержание
1. [Введение](#введение)
2. [Подготовка среды](#подготовка-среды)
3. [Задача 1: Базовое приложение WeatherForecast](#задача-1-базовое-приложение-weatherforecast)
4. [Задача 2: REST API для TodoItems](#задача-2-rest-api-для-todoitems)
5. [Задача 3: Объект передачи данных (DTO)](#задача-3-объект-передачи-данных-dto)
6. [Задача 5: Клиентское приложение](#задача-5-клиентское-приложение)
7. [Задача 6: Развертывание в облаке (Render.com)](#задача-6-развертывание-в-облаке-rendercom)
8. [Тестирование с помощью Postman](#тестирование-с-помощью-postman)

---

## Введение

В оригинальной инструкции используется **ASP.NET Core (C#)**. В данной работе мы реализуем тот же функционал на **Python** с использованием фреймворка **FastAPI**, который является современным аналогом ASP.NET Core в мире Python.

### Соответствие технологий:

| ASP.NET Core (C#) | Python (FastAPI) |
|-------------------|------------------|
| ASP.NET Core Web API | FastAPI |
| Entity Framework Core | SQLAlchemy ORM |
| InMemory Database | SQLite |
| `[HttpGet]`, `[HttpPost]` атрибуты | `@app.get()`, `@app.post()` декораторы |
| `TodoContext : DbContext` | `Base = declarative_base()` |
| `TodoItemDTO` (C# class) | `TodoItemDTO(BaseModel)` (Pydantic) |
| `dotnet run` | `python main.py` или `uvicorn main:app` |

---

## Подготовка среды

### Шаг 1. Установка Python

Установите Python 3.10+ с официального сайта: https://www.python.org/downloads/

Проверьте установку:
```bash
python --version
```

### Шаг 2. Установка Visual Studio Code

Установите IDE: https://code.visualstudio.com/

Установите расширение **Python** для VS Code от Microsoft.

### Шаг 3. Создание структуры проекта

Откройте терминал и выполните:

```bash
mkdir TodoApi
cd TodoApi
mkdir app
mkdir static
```

Откройте папку в VS Code:
```bash
code .
```

### Шаг 4. Создание виртуального окружения и установка зависимостей

```bash
python -m venv venv

# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install fastapi uvicorn sqlalchemy pydantic
```

Создайте файл `requirements.txt`:

```txt
fastapi==0.110.0
uvicorn[standard]==0.27.1
sqlalchemy==2.0.27
pydantic==2.6.1
```

---

## Задача 1: Базовое приложение WeatherForecast

В отличие от ASP.NET Core, в FastAPI нет встроенного шаблона WeatherForecast. Мы создадим его вручную как первый эндпоинт нашего приложения.

### Шаг 1. Создаём файл `main.py`

```python
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import List, Optional
import random

app = FastAPI(title="TodoApi")

# Модель данных для прогноза погоды (аналог WeatherForecast.cs)
class WeatherForecast(BaseModel):
    date: datetime
    temperatureC: int
    temperatureF: int
    summary: Optional[str] = None

SUMMARIES = [
    "Freezing", "Bracing", "Chilly", "Cool", "Mild",
    "Warm", "Balmy", "Hot", "Sweltering", "Scorching"
]

# Аналог [HttpGet] метода Get() в WeatherForecastController.cs
@app.get("/WeatherForecast", response_model=List[WeatherForecast])
def get_weather_forecast():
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)
```

### Шаг 2. Запуск приложения

```bash
python main.py
```

Или альтернативно:
```bash
uvicorn main:app --reload --port 5001
```

В браузере перейдите по адресу:
```
http://localhost:5001/WeatherForecast
```

Вы увидите JSON с прогнозом погоды:
```json
[
  {
    "date": "2025-05-12T01:11:29.408",
    "temperatureC": 27,
    "temperatureF": 80,
    "summary": "Warm"
  },
  ...
]
```

**Бонус:** FastAPI автоматически генерирует Swagger UI документацию по адресу:
```
http://localhost:5001/docs
```

---

## Задача 2: REST API для TodoItems

### Шаг 1. Создаём контекст базы данных

Создайте файл `app/database.py` (аналог `TodoContext.cs`):

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL базы данных (SQLite файл)
SQLALCHEMY_DATABASE_URL = "sqlite:///./todo.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Шаг 2. Создаём модель данных

Создайте файл `app/models.py` (аналог `TodoItem.cs`):

```python
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base

class TodoItem(Base):
    __tablename__ = "TodoItems"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    is_complete = Column(Boolean, default=False)
    secret = Column(String, nullable=True)  # Секретное поле для задачи 3
```

В C# аналогичная модель выглядит так:
```csharp
public class TodoItem
{
    public long Id { get; set; }
    public string Name { get; set; }
    public bool IsComplete { get; set; }
    public string Secret { get; set; }
}
```

### Шаг 3. Создаём схемы Pydantic

Создайте файл `app/schemas.py`:

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# DTO без поля Secret (для задачи 3)
class TodoItemDTO(BaseModel):
    id: int
    name: str
    isComplete: bool

    class Config:
        from_attributes = True

# Схема для создания (без ID)
class TodoItemCreate(BaseModel):
    name: str
    isComplete: bool = False

# Схема для прогноза погоды
class WeatherForecast(BaseModel):
    date: datetime
    temperatureC: int
    temperatureF: int
    summary: Optional[str] = None
```

### Шаг 4. Создаём пустой файл `app/__init__.py`

```bash
# Этот файл нужен для того, чтобы Python считал папку пакетом
touch app/__init__.py
```

### Шаг 5. Дополняем `main.py` методами CRUD

Полный код `main.py`:

```python
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from typing import List
import random
from datetime import datetime, timedelta

from app.database import engine, Base, SessionLocal
from app.models import TodoItem
from app.schemas import TodoItemDTO, TodoItemCreate, WeatherForecast

# Создаём таблицы при старте
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TodoApi")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== WeatherForecast ==========
SUMMARIES = ["Freezing", "Bracing", "Chilly", "Cool", "Mild",
             "Warm", "Balmy", "Hot", "Sweltering", "Scorching"]

@app.get("/WeatherForecast", response_model=List[WeatherForecast])
def get_weather_forecast():
    forecasts = []
    for index in range(1, 6):
        temperature_c = random.randint(-20, 55)
        forecasts.append(WeatherForecast(
            date=datetime.now() + timedelta(days=index),
            temperatureC=temperature_c,
            temperatureF=32 + int(temperature_c / 0.5556),
            summary=random.choice(SUMMARIES)
        ))
    return forecasts

# ========== TodoItems CRUD ==========

# Преобразование модели в DTO (аналог private static TodoItemDTO ItemToDTO)
def item_to_dto(todo_item: TodoItem) -> TodoItemDTO:
    return TodoItemDTO(
        id=todo_item.id,
        name=todo_item.name,
        isComplete=todo_item.is_complete
    )

# GET: /api/TodoItems - получение всех задач
@app.get("/api/TodoItems", response_model=List[TodoItemDTO])
def get_todo_items():
    db = SessionLocal()
    try:
        items = db.query(TodoItem).all()
        return [item_to_dto(item) for item in items]
    finally:
        db.close()

# GET: /api/TodoItems/{id} - получение одной задачи
@app.get("/api/TodoItems/{item_id}", response_model=TodoItemDTO)
def get_todo_item(item_id: int):
    db = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")
        return item_to_dto(todo_item)
    finally:
        db.close()

# POST: /api/TodoItems - создание новой задачи
@app.post("/api/TodoItems", response_model=TodoItemDTO, 
          status_code=status.HTTP_201_CREATED)
def create_todo_item(todo_dto: TodoItemCreate, response: Response):
    db = SessionLocal()
    try:
        new_item = TodoItem(
            name=todo_dto.name,
            is_complete=todo_dto.isComplete,
            secret="hidden_secret_value"
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        response.headers["Location"] = f"/api/TodoItems/{new_item.id}"
        return item_to_dto(new_item)
    finally:
        db.close()

# PUT: /api/TodoItems/{id} - обновление задачи
@app.put("/api/TodoItems/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_todo_item(item_id: int, todo_dto: TodoItemDTO):
    if item_id != todo_dto.id:
        raise HTTPException(status_code=400, detail="ID mismatch")
    db = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")
        todo_item.name = todo_dto.name
        todo_item.is_complete = todo_dto.isComplete
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    finally:
        db.close()

# DELETE: /api/TodoItems/{id} - удаление задачи
@app.delete("/api/TodoItems/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo_item(item_id: int):
    db = SessionLocal()
    try:
        todo_item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
        if todo_item is None:
            raise HTTPException(status_code=404, detail="Item not found")
        db.delete(todo_item)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    finally:
        db.close()

# ========== Клиентское приложение ==========
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
def read_index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)
```

### Шаг 6. Сравнение с ASP.NET Core

Структура проекта на Python:
```
TodoApi/
├── app/
│   ├── __init__.py
│   ├── database.py    ← аналог TodoContext.cs
│   ├── models.py      ← аналог TodoItem.cs
│   └── schemas.py     ← аналог TodoItemDTO.cs
├── static/            ← клиентское приложение
│   ├── index.html
│   ├── site.js
│   └── site.css
├── main.py            ← аналог Startup.cs + Controllers
└── requirements.txt   ← аналог .csproj
```

---

## Задача 3: Объект передачи данных (DTO)

DTO (Data Transfer Object) используется для:
- Скрытия свойств, которые не должны передаваться клиенту
- Ограничения вводимых данных (защита от избыточной публикации)
- Уменьшения размера полезной нагрузки

### Демонстрация работы DTO

В нашей модели `TodoItem` есть поле `secret`, которое **не должно передаваться клиенту**.

В `app/schemas.py` мы создали `TodoItemDTO` без поля `secret`:

```python
class TodoItemDTO(BaseModel):
    id: int
    name: str
    isComplete: bool
    # Поле secret НАМЕРЕННО отсутствует
```

### Тестирование DTO

**Тест 1:** Попытка отправить `secret` через POST:
```bash
curl -X POST http://localhost:5001/api/TodoItems \
  -H "Content-Type: application/json" \
  -d '{"name":"test","isComplete":true,"secret":"my_password"}'
```

Ответ (поле `secret` отброшено схемой):
```json
{"id":1,"name":"test","isComplete":true}
```

**Тест 2:** GET-запрос — поле `secret` не возвращается:
```bash
curl http://localhost:5001/api/TodoItems
```

Ответ:
```json
[{"id":1,"name":"test","isComplete":true}]
```

**Тест 3:** Прямая проверка БД — поле `secret` хранится на сервере:
```python
from app.database import SessionLocal
from app.models import TodoItem
db = SessionLocal()
items = db.query(TodoItem).all()
for item in items:
    print(f'ID={item.id}, secret={item.secret}')
# Вывод: ID=1, secret='hidden_secret_value'
```

---

## Задача 5: Клиентское приложение

Создаём SPA (Single Page Application) на чистом HTML/CSS/JS, который взаимодействует с REST API через Fetch API.

### Файл `static/index.html`

```html
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Список задач</title>
    <link rel="stylesheet" href="/static/site.css">
</head>
<body>
    <h1>Список задач</h1>
    <div id="addTodo">
        <h2>Добавить новую задачу</h2>
        <input type="text" id="add-name" placeholder="Новая задача">
        <button id="add-button">Добавить</button>
    </div>
    <div id="todos">
        <h2>Список задач</h2>
        <table>
            <thead>
                <tr><th>Название</th><th>Выполнено</th><th>Действия</th></tr>
            </thead>
            <tbody id="todos-list"></tbody>
        </table>
    </div>
    <div id="editTodo" style="display: none">
        <h2>Редактировать задачу</h2>
        <input type="hidden" id="edit-id">
        <input type="text" id="edit-name">
        <input type="checkbox" id="edit-isComplete">
        <label for="edit-isComplete">Выполнено</label>
        <button id="save-button">Сохранить</button>
        <button id="cancel-button">Отмена</button>
    </div>
    <script src="/static/site.js"></script>
</body>
</html>
```

### Файл `static/site.js`

JavaScript с Fetch API для всех CRUD операций (см. полный код в файле `static/site.js`).

### Файл `static/site.css`

Стили оформления (см. полный код в файле `static/site.css`).

### Запуск клиента

После запуска `python main.py` откройте в браузере:
```
http://localhost:5001/
```

---

## Задача 6: Развертывание в облаке (Render.com)

### Шаг 1. Создаём `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=10000
EXPOSE 10000

CMD uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Шаг 2. Создаём репозиторий на GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/TodoApi.git
git push -u origin main
```

### Шаг 3. Развёртывание на Render.com

1. Зарегистрируйтесь на https://render.com
2. Нажмите **New > Web Service**
3. Подключите свой GitHub репозиторий
4. Настройки:
   - **Environment**: Docker
   - **Region**: Frankfurt (ближайший к РФ)
   - **Plan**: Free
5. Нажмите **Create Web Service**

После сборки приложение будет доступно по URL вида:
```
https://todoapi-xxxx.onrender.com/
```

---

## Тестирование с помощью Postman

### Установка Postman

Скачайте: https://www.postman.com/downloads/

### Тестирование POST

1. Метод: **POST**
2. URL: `http://localhost:5001/api/TodoItems`
3. Body → raw → JSON:
```json
{
    "name": "walk dog",
    "isComplete": true
}
```
4. Send → ожидаем статус **201 Created**

### Тестирование GET (все задачи)

1. Метод: **GET**
2. URL: `http://localhost:5001/api/TodoItems`
3. Send → ожидаем статус **200 OK** и массив JSON

### Тестирование GET (одна задача)

1. Метод: **GET**
2. URL: `http://localhost:5001/api/TodoItems/1`
3. Send → ожидаем статус **200 OK**

### Тестирование PUT

1. Метод: **PUT**
2. URL: `http://localhost:5001/api/TodoItems/1`
3. Body → raw → JSON:
```json
{
    "id": 1,
    "name": "feed fish",
    "isComplete": true
}
```
4. Send → ожидаем статус **204 No Content**

### Тестирование DELETE

1. Метод: **DELETE**
2. URL: `http://localhost:5001/api/TodoItems/1`
3. Send → ожидаем статус **204 No Content**

---

## Заключение

В результате выполнения практической работы:

1. ✅ Реализовано базовое тестовое приложение **WeatherForecast**
2. ✅ Разработан полноценный **REST API** для управления списком дел с использованием FastAPI и SQLAlchemy
3. ✅ Реализован **DTO-паттерн** для сокрытия секретного поля
4. ✅ Разработано **клиентское SPA-приложение** на HTML/CSS/JS
5. ✅ Подготовлена возможность **развёртывания в облаке** на Render.com

Несмотря на то, что используется другая платформа (Python вместо C#), архитектурные принципы REST API остаются неизменными: разделение модели/контроллера/представления, использование стандартных HTTP-методов, JSON-сериализация и применение DTO для безопасности.
