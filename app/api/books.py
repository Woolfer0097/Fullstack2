from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.crud import book as book_crud
from app.db.session import get_db
from app.models.book import Book
from app.schemas.book import BookCreate, BookResponse


router = APIRouter(prefix="/books", tags=["books"])


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate, db: Session = Depends(get_db)) -> Book:
    return book_crud.create_book(db=db, book=book)


@router.get("", response_model=list[BookResponse])
def read_books(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[Book]:
    return book_crud.get_books(db=db, skip=skip, limit=limit)


@router.get("/{book_id}", response_model=BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)) -> Book:
    book = book_crud.get_book(db=db, book_id=book_id)

    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    return book
