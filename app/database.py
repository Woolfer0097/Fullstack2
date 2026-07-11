from typing import Any

from sqlalchemy import Integer, String, create_engine, event, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config.config import get_settings


DATABASE_URL = get_settings().database_url


def create_configured_engine(database_url: str) -> Engine:
    is_sqlite_database = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite_database else {}

    configured_engine = create_engine(database_url, connect_args=connect_args)

    if not is_sqlite_database:
        return configured_engine

    @event.listens_for(configured_engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()

    return configured_engine


engine = create_configured_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


class Base(DeclarativeBase):
    pass


def import_registered_models() -> None:
    from app.models import author, book, genre, profile, user  # noqa: F401


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def initialize_database() -> None:
    import_registered_models()
    validate_database_schema(engine, allow_missing_tables=True)
    Base.metadata.create_all(bind=engine)
    validate_database_schema(engine)


def validate_database_schema(
    database_engine: Engine,
    allow_missing_tables: bool = False,
) -> None:
    import_registered_models()
    database_inspector = inspect(database_engine)
    incompatible_schema_parts: list[str] = []

    for table_name, table in Base.metadata.tables.items():
        if not database_inspector.has_table(table_name):
            if allow_missing_tables:
                continue

            incompatible_schema_parts.append(f"missing table '{table_name}'")
            continue

        existing_columns = {
            column["name"] for column in database_inspector.get_columns(table_name)
        }
        required_columns = {column.name for column in table.columns}
        missing_columns = sorted(required_columns - existing_columns)

        if missing_columns:
            formatted_columns = ", ".join(missing_columns)
            incompatible_schema_parts.append(
                f"missing columns on '{table_name}': {formatted_columns}",
            )

    incompatible_schema_parts.extend(
        validate_relationship_schema_constraints(database_inspector),
    )

    if not incompatible_schema_parts:
        return

    schema_description = "; ".join(incompatible_schema_parts)
    raise RuntimeError(
        "Database schema is incompatible with the current models. "
        f"Problems found: {schema_description}. "
        "Run a migration or reset the configured SQLite database after backing up data."
    )


def validate_relationship_schema_constraints(database_inspector: Any) -> list[str]:
    schema_problems: list[str] = []

    if database_inspector.has_table("authors"):
        schema_problems.extend(
            validate_columns(
                database_inspector,
                "authors",
                {
                    "id": {"type": Integer, "nullable": False},
                    "name": {"type": String, "nullable": False},
                    "birth_year": {"type": Integer, "nullable": False},
                },
            ),
        )
        schema_problems.extend(
            validate_primary_key(database_inspector, "authors", ("id",)),
        )

    if database_inspector.has_table("genres"):
        schema_problems.extend(
            validate_columns(
                database_inspector,
                "genres",
                {
                    "id": {"type": Integer, "nullable": False},
                    "name": {"type": String, "nullable": False},
                },
            ),
        )
        schema_problems.extend(
            validate_primary_key(database_inspector, "genres", ("id",)),
        )
        schema_problems.extend(
            validate_unique_columns(database_inspector, "genres", ("name",)),
        )

    if database_inspector.has_table("books"):
        schema_problems.extend(
            validate_primary_key(database_inspector, "books", ("id",)),
        )
        schema_problems.extend(
            validate_columns(
                database_inspector,
                "books",
                {
                    "author_id": {"type": Integer, "nullable": False},
                },
            ),
        )
        schema_problems.extend(
            validate_foreign_key(
                database_inspector,
                "books",
                ("author_id",),
                "authors",
                ("id",),
            ),
        )

    if database_inspector.has_table("users"):
        schema_problems.extend(
            validate_primary_key(database_inspector, "users", ("id",)),
        )

    if database_inspector.has_table("profiles"):
        schema_problems.extend(
            validate_columns(
                database_inspector,
                "profiles",
                {
                    "user_id": {"type": Integer, "nullable": False},
                },
            ),
        )
        schema_problems.extend(
            validate_unique_columns(database_inspector, "profiles", ("user_id",)),
        )
        schema_problems.extend(
            validate_foreign_key(
                database_inspector,
                "profiles",
                ("user_id",),
                "users",
                ("id",),
            ),
        )

    if database_inspector.has_table("book_genres"):
        schema_problems.extend(
            validate_columns(
                database_inspector,
                "book_genres",
                {
                    "book_id": {"type": Integer, "nullable": False},
                    "genre_id": {"type": Integer, "nullable": False},
                },
            ),
        )
        schema_problems.extend(
            validate_primary_key(
                database_inspector,
                "book_genres",
                ("book_id", "genre_id"),
            ),
        )
        schema_problems.extend(
            validate_foreign_key(
                database_inspector,
                "book_genres",
                ("book_id",),
                "books",
                ("id",),
            ),
        )
        schema_problems.extend(
            validate_foreign_key(
                database_inspector,
                "book_genres",
                ("genre_id",),
                "genres",
                ("id",),
            ),
        )

    return schema_problems


def validate_columns(
    database_inspector: Any,
    table_name: str,
    required_columns: dict[str, dict[str, Any]],
) -> list[str]:
    existing_columns = {
        column["name"]: column
        for column in database_inspector.get_columns(table_name)
    }
    column_problems: list[str] = []

    for column_name, expectations in required_columns.items():
        existing_column = existing_columns.get(column_name)

        if existing_column is None:
            column_problems.append(f"'{table_name}.{column_name}' is missing")
            continue

        expected_type = expectations.get("type")
        has_expected_type = expected_type is None or isinstance(
            existing_column["type"],
            expected_type,
        )

        if not has_expected_type:
            column_problems.append(
                f"'{table_name}.{column_name}' must be {expected_type.__name__}",
            )

        expected_nullable = expectations.get("nullable")
        if expected_nullable is None:
            continue

        if existing_column.get("nullable") is not expected_nullable:
            nullability = "nullable" if expected_nullable else "not nullable"
            column_problems.append(
                f"'{table_name}.{column_name}' must be {nullability}",
            )

    return column_problems


def validate_foreign_key(
    database_inspector: Any,
    table_name: str,
    local_columns: tuple[str, ...],
    referred_table: str,
    referred_columns: tuple[str, ...],
) -> list[str]:
    for foreign_key in database_inspector.get_foreign_keys(table_name):
        if tuple(foreign_key.get("constrained_columns", ())) != local_columns:
            continue

        if foreign_key.get("referred_table") != referred_table:
            continue

        if tuple(foreign_key.get("referred_columns", ())) == referred_columns:
            return []

    local_description = ", ".join(local_columns)
    referred_description = ", ".join(referred_columns)
    return [
        f"'{table_name}({local_description})' must reference "
        f"'{referred_table}({referred_description})'",
    ]


def validate_primary_key(
    database_inspector: Any,
    table_name: str,
    required_columns: tuple[str, ...],
) -> list[str]:
    primary_key = database_inspector.get_pk_constraint(table_name)
    constrained_primary_key_columns = tuple(
        primary_key.get("constrained_columns") or (),
    )

    if constrained_primary_key_columns == required_columns:
        return []

    columns_description = ", ".join(required_columns)
    return [f"'{table_name}({columns_description})' must be the primary key"]


def validate_unique_columns(
    database_inspector: Any,
    table_name: str,
    required_columns: tuple[str, ...],
) -> list[str]:
    primary_key = database_inspector.get_pk_constraint(table_name)
    constrained_primary_key_columns = tuple(
        primary_key.get("constrained_columns") or (),
    )

    if constrained_primary_key_columns == required_columns:
        return []

    for unique_constraint in database_inspector.get_unique_constraints(table_name):
        if tuple(unique_constraint.get("column_names", ())) == required_columns:
            return []

    for index in database_inspector.get_indexes(table_name):
        if not index.get("unique"):
            continue

        if tuple(index.get("column_names", ())) == required_columns:
            return []

    columns_description = ", ".join(required_columns)
    return [f"'{table_name}({columns_description})' must be unique"]
