from app.database import Base, SessionLocal, engine
from app.models.author import Author  # noqa: F401
from app.models.book import Book
from app.models.genre import Genre  # noqa: F401
from app.models.profile import Profile  # noqa: F401
from app.repositories.book_repository import BookRepository

Base.metadata.create_all(bind=engine)

db = SessionLocal()

author = Author(name="Мартин Клеппман", birth_year=1984)
db.add(author)
db.commit()
db.refresh(author)

book = Book(
    title="Высоконагруженные приложения",
    author=author,
)

repository = BookRepository(db)
repository.create(book)

books = repository.get_all()

for book in books:
    print(book.id, book.title, book.author.name)

db.close()
