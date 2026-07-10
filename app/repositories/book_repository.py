from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.book import Book


class BookRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, book: Book) -> Book:
        return self._save(book)

    def get_all(self) -> list[Book]:
        return (
            self.db.query(Book)
            .options(joinedload(Book.author), selectinload(Book.genres))
            .all()
        )

    def get_by_id(self, book_id: int) -> Book | None:
        return (
            self.db.query(Book)
            .options(joinedload(Book.author), selectinload(Book.genres))
            .filter(Book.id == book_id)
            .first()
        )

    def update(self, book: Book) -> Book:
        return self._save(book)

    def delete(self, book: Book) -> None:
        self.db.delete(book)
        self.db.commit()

    def _save(self, book: Book) -> Book:
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)

        saved_book = self.get_by_id(book.id)

        if saved_book is None:
            raise RuntimeError("Saved book could not be loaded after commit")

        return saved_book
