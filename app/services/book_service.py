from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.genre import Genre
from app.repositories.author_repository import AuthorRepository
from app.repositories.book_repository import BookRepository
from app.repositories.genre_repository import GenreRepository
from app.schemas.book import BookCreate, BookUpdate


class BookService:

    def __init__(self, db: Session):
        self.repository = BookRepository(db)
        self.author_repository = AuthorRepository(db)
        self.genre_repository = GenreRepository(db)

    def create_book(self, schema: BookCreate) -> Book:
        author = self.author_repository.get_by_id(schema.author_id)

        if author is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Author not found",
            )

        book = Book(
            title=schema.title,
            author=author,
            genres=self._get_genres_by_ids(schema.genre_ids),
        )

        return self.repository.create(book)

    def get_books(self) -> list[Book]:
        return self.repository.get_all()

    def get_book(self, book_id: int) -> Book:
        book = self.repository.get_by_id(book_id)

        if book is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found",
            )

        return book

    def update_book(self, book_id: int, schema: BookUpdate) -> Book:
        if schema.title is None and schema.author_id is None and schema.genre_ids is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided",
            )

        book = self.get_book(book_id)

        if schema.title is not None:
            book.title = schema.title

        if schema.author_id is not None:
            author = self.author_repository.get_by_id(schema.author_id)

            if author is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Author not found",
                )

            book.author = author

        if schema.genre_ids is not None:
            book.genres = self._get_genres_by_ids(schema.genre_ids)

        return self.repository.update(book)

    def delete_book(self, book_id: int) -> None:
        book = self.get_book(book_id)

        self.repository.delete(book)

    def _get_genres_by_ids(self, genre_ids: list[int]) -> list[Genre]:
        if not genre_ids:
            return []

        unique_genre_ids = list(dict.fromkeys(genre_ids))
        genres = self.genre_repository.get_by_ids(unique_genre_ids)
        found_genre_ids = {genre.id for genre in genres}
        missing_genre_ids = sorted(set(unique_genre_ids) - found_genre_ids)

        if missing_genre_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Genres not found: {missing_genre_ids}",
            )

        return genres
