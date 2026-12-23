from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import settings

# SQLite requires check_same_thread=False because FastAPI handles requests across threads.
# PostgreSQL does NOT use this argument—this conditional makes switching to Postgres effortless later.
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy 2.0 database models."""
    pass


def get_db():
    """Dependency that yields a scoped database session per request and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
