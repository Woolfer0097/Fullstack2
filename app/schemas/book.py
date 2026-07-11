from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


PositiveId = Annotated[int, Field(gt=0)]


class AuthorChoice(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class GenreChoice(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author_id: int = Field(
        gt=0,
        description="ID автора. Получите список вариантов в GET /authors/choices.",
        examples=[1],
    )
    genre_ids: list[PositiveId] = Field(
        default_factory=list,
        description="ID жанров. Получите список вариантов в GET /genres/choices.",
        examples=[[1, 2]],
    )


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author_id: int | None = Field(
        default=None,
        gt=0,
        description="ID автора. Получите список вариантов в GET /authors/choices.",
        examples=[1],
    )
    genre_ids: list[PositiveId] | None = Field(
        default=None,
        description="Полный новый список ID жанров из GET /genres/choices.",
        examples=[[1, 2]],
    )


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: AuthorChoice
    genres: list[GenreChoice]


class AuthorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    birth_year: int = Field(ge=0, le=2100)


class AuthorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    birth_year: int | None = Field(default=None, ge=0, le=2100)


class BookSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class AuthorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    birth_year: int
    books: list[BookSummary] = Field(default_factory=list)


class GenreCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class GenreUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)


class GenreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    books: list[BookSummary] = Field(default_factory=list)
