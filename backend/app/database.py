"""
Step 6-7 concept: PostgreSQL + SQLAlchemy.

- `engine`   -> the actual connection to Postgres
- `SessionLocal` -> factory that creates a DB "conversation" (session) per request
- `Base`     -> the class every model (table) will inherit from
- `get_db`   -> a FastAPI dependency (Step 8: Depends()) that hands each request
                a fresh session and guarantees it's closed afterwards
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
