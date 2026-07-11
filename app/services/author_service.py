from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.author import Author
from app.repositories.author_repository import AuthorRepository
from app.schemas.book import AuthorCreate, AuthorUpdate


class AuthorService:
    def __init__(self, db: Session):
        self.repository = AuthorRepository(db)

    def create_author(self, schema: AuthorCreate) -> Author:
        author = Author(name=schema.name, birth_year=schema.birth_year)

        return self.repository.create(author)

    def get_authors(self) -> list[Author]:
        return self.repository.get_all()

    def get_author(self, author_id: int) -> Author:
        author = self.repository.get_by_id(author_id)

        if author is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Author not found",
            )

        return author

    def update_author(self, author_id: int, schema: AuthorUpdate) -> Author:
        if schema.name is None and schema.birth_year is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided",
            )

        author = self.get_author(author_id)

        if schema.name is not None:
            author.name = schema.name

        if schema.birth_year is not None:
            author.birth_year = schema.birth_year

        return self.repository.update(author)

    def delete_author(self, author_id: int) -> None:
        author = self.get_author(author_id)

        self.repository.delete(author)
