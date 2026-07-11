from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.book import AuthorChoice, AuthorCreate, AuthorResponse, AuthorUpdate
from app.services.author_service import AuthorService

router = APIRouter(prefix="/authors", tags=["authors"])


def get_author_service(db: Session = Depends(get_db)) -> AuthorService:
    return AuthorService(db)


@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(
    schema: AuthorCreate,
    service: AuthorService = Depends(get_author_service),
):
    return service.create_author(schema)


@router.get("/", response_model=list[AuthorResponse])
def get_authors(service: AuthorService = Depends(get_author_service)):
    return service.get_authors()


@router.get(
    "/choices",
    response_model=list[AuthorChoice],
    summary="Список авторов для выбора при создании книги",
)
def get_author_choices(service: AuthorService = Depends(get_author_service)):
    return service.get_authors()


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(
    author_id: int,
    service: AuthorService = Depends(get_author_service),
):
    return service.get_author(author_id)


@router.patch("/{author_id}", response_model=AuthorResponse)
def update_author(
    author_id: int,
    schema: AuthorUpdate,
    service: AuthorService = Depends(get_author_service),
):
    return service.update_author(author_id, schema)


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(
    author_id: int,
    service: AuthorService = Depends(get_author_service),
) -> None:
    service.delete_author(author_id)
