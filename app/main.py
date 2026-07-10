import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI


def ensure_project_root_on_import_path() -> None:
    if __package__:
        return

    project_root = Path(__file__).resolve().parents[1]
    project_root_path = str(project_root)

    if project_root_path in sys.path:
        return

    sys.path.insert(0, project_root_path)


ensure_project_root_on_import_path()

from app.api.health import router as health_router  # noqa: E402
from app.config.config import get_settings  # noqa: E402
from app.database import initialize_database  # noqa: E402
from app.handlers.authors import router as authors_router  # noqa: E402
from app.handlers.auth import router as auth_router  # noqa: E402
from app.handlers.books import router as books_router  # noqa: E402
from app.handlers.genres import router as genres_router  # noqa: E402
from app.handlers.profiles import router as profiles_router  # noqa: E402
from app.handlers.users import router as users_router  # noqa: E402
from app.models.author import Author  # noqa: E402,F401
from app.models.book import Book  # noqa: E402,F401
from app.models.genre import Genre  # noqa: E402,F401
from app.models.profile import Profile  # noqa: E402,F401
from app.models.user import User  # noqa: E402,F401

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

initialize_database()
app.include_router(auth_router)
app.include_router(authors_router)
app.include_router(books_router)
app.include_router(genres_router)
app.include_router(profiles_router)
app.include_router(users_router)
app.include_router(health_router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": f"{settings.app_name} is running"}


if __name__ == '__main__':
    uvicorn.run(app, host=settings.host, port=settings.port, log_level="DEBUG" if settings.debug else "INFO")
