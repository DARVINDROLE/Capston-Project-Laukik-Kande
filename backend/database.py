"""
database.py
------------
Sets up the SQLAlchemy engine, session factory, and declarative Base
used by every model in models.py. Also exposes get_db(), the single
shared FastAPI dependency that hands out (and cleans up) a DB session
for every endpoint in the app -- including the endpoints added later
by the algorithms engine (Section 2) and the AI quick-add feature
(Section 3), since they all live on this same backend/database.

Using SQLite for zero-setup local development. Swapping to Postgres
later only requires changing SQLALCHEMY_DATABASE_URL.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./taskflow.db"

# check_same_thread=False is required for SQLite when it's accessed from
# multiple threads, which FastAPI/uvicorn do by default.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Shared FastAPI dependency (Section 1, Task 6).

    Yields a SQLAlchemy Session and guarantees it is closed after the
    request finishes, even if the endpoint raises. Every endpoint that
    talks to the database -- CRUD, stats, the Section 2 sort/search
    endpoints, and the Section 3 quick-add endpoint -- depends on this
    single function via Depends(get_db), so the session-management
    logic is written exactly once.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()