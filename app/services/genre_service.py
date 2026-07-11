from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.genre import Genre
from app.repositories.genre_repository import GenreRepository
from app.schemas.book import GenreCreate, GenreUpdate


class GenreService:
    def __init__(self, db: Session):
        self.repository = GenreRepository(db)

    def create_genre(self, schema: GenreCreate) -> Genre:
        existing_genre = self.repository.get_by_name(schema.name)

        if existing_genre is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Genre with this name already exists",
            )

        return self.repository.create(Genre(name=schema.name))

    def get_genres(self) -> list[Genre]:
        return self.repository.get_all()

    def get_genre(self, genre_id: int) -> Genre:
        genre = self.repository.get_by_id(genre_id)

        if genre is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Genre not found",
            )

        return genre

    def update_genre(self, genre_id: int, schema: GenreUpdate) -> Genre:
        if schema.name is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided",
            )

        existing_genre = self.repository.get_by_name(schema.name)

        if existing_genre is not None and existing_genre.id != genre_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Genre with this name already exists",
            )

        genre = self.get_genre(genre_id)
        genre.name = schema.name

        return self.repository.update(genre)

    def delete_genre(self, genre_id: int) -> None:
        genre = self.get_genre(genre_id)

        self.repository.delete(genre)
