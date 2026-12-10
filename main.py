
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, ConfigDict, Field

from database import engine, Base, get_db
from model.book import Book

# Create database table
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Library Management System",
    description="Simple Library Management API",
    version="1.0"
)


# Request Model
class BookCreate(BaseModel):
    isbn: str
    name: str
    category: str
    count: int = Field(ge=0)


class BookUpdate(BaseModel):
    name: str
    category: str
    count: int = Field(ge=0)


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    isbn: str
    name: str
    category: str
    count: int


# 1. Add Book
@app.post("/books", response_model=BookResponse)
def add_book(book: BookCreate, db: Session = Depends(get_db)):

    existing_book = db.query(Book).filter(
        Book.isbn == book.isbn
    ).first()

    if existing_book:
        raise HTTPException(
            status_code=400,
            detail="ISBN already exists"
        )

    new_book = Book(
        isbn=book.isbn,
        name=book.name,
        category=book.category,
        count=book.count
    )

    db.add(new_book)

    try:
        db.commit()
        db.refresh(new_book)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="ISBN already exists"
        )

    return new_book


# 2. Update Book
@app.put("/books/{isbn}", response_model=BookResponse)
def update_book(
    isbn: str,
    book: BookUpdate,
    db: Session = Depends(get_db)
):

    existing_book = db.query(Book).filter(
        Book.isbn == isbn
    ).first()

    if not existing_book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    existing_book.name = book.name
    existing_book.category = book.category
    existing_book.count = book.count

    db.commit()
    db.refresh(existing_book)

    return existing_book

# 4. Get Available Books
@app.get("/books/available", response_model=list[BookResponse])
def available_books(db: Session = Depends(get_db)):

    books = db.query(Book).filter(
        Book.count > 0
    ).all()

    return books

# 3. Fetch Book by ISBN
@app.get("/books/{isbn}", response_model=BookResponse)
def fetch_book(isbn: str, db: Session = Depends(get_db)):

    book = db.query(Book).filter(
        Book.isbn == isbn
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book





# 5. Delete Book by ISBN
@app.delete("/books/delete/{isbn}")
def delete_book(isbn: str, db: Session = Depends(get_db)):

    book = db.query(Book).filter(
        Book.isbn == isbn
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to Library Management System",
        "docs": "/docs"
    }
