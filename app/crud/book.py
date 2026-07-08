from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.schemas.book import BookCreate


def create_book(db: Session, book: BookCreate) -> Book:
    book_record = Book(**book.model_dump())

    db.add(book_record)
    db.commit()
    db.refresh(book_record)

    return book_record


def get_book(db: Session, book_id: int) -> Book | None:
    return db.get(Book, book_id)


def get_books(db: Session, skip: int = 0, limit: int = 100) -> list[Book]:
    statement = select(Book).offset(skip).limit(limit)

    return list(db.scalars(statement).all())
