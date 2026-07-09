from fastapi import FastAPI

from app.api.health import router as health_router
from app.config.config import get_settings
from app.database import Base, engine
from app.handlers.books import router as books_router
from app.models.book import Book  # noqa: F401

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

Base.metadata.create_all(bind=engine)
app.include_router(books_router)
app.include_router(health_router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": f"{settings.app_name} is running"}
