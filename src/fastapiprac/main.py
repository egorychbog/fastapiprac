
import json
import uvicorn

from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


# Создание приложения
app = FastAPI(
    title="FastAPIPractice",
    description="First FastAPI application",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Загрузка данных из JSON
DATA_FILE = Path(__file__).with_name("data.json")

with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)


# Сохранение данных в JSON
def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# Модель книги
class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int
    genre: str
    price: float
    in_stock: bool


# 1. Получение всех книг
@app.get("/books", response_model=list[Book])
async def get_books():
    return data["books"]


# 2. Получение книги по ID
@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            return book

    raise HTTPException(status_code=404, detail="Книга не найдена")


# 3. Добавление новой книги
@app.post("/books", response_model=Book)
async def add_book(book: Book):

    for existing_book in data["books"]:
        if existing_book["id"] == book.id:
            raise HTTPException(status_code=409, detail="Такой ID уже существует")

    data["books"].append(book.model_dump())
    save_data()

    return book


# 4. Удаление книги по ID
@app.delete("/books/{book_id}")
async def delete_book(book_id: int):

    for book in data["books"]:
        if book["id"] == book_id:
            data["books"].remove(book)
            save_data()
            return {"message": "Книга удалена"}

    raise HTTPException(status_code=404, detail="Книга не найдена")


# 5. Обновление книги по ID
@app.put("/books/{book_id}", response_model=Book)
async def update_book(book_id: int, updated_book: Book):

    for index, book in enumerate(data["books"]):
        if book["id"] == book_id:

            updated_data = updated_book.model_dump()
            updated_data["id"] = book_id

            data["books"][index] = updated_data
            save_data()

            return updated_data

    raise HTTPException(status_code=404, detail="Книга не найдена")


# Запуск приложения
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
