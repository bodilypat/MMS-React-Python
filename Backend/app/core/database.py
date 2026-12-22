# Medical Management System
# app/core/database.py

from collections.abc import Generator

from sqlalchemy import Engine, create_engine  # type: ignore[import-not-found]
from sqlalchemy.orm import Session, declarative_base, sessionmaker  # type: ignore[import-not-found]

from .config import settings

engine: Engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)
Base = declarative_base()


# Dependency for FastAPI routes
def get_db() -> Generator[Session, None, None]:
    """Provide a database session for the lifetime of a request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

    