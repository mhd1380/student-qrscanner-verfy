# app/db.py
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from .resources import DB_PATH

# ایجاد پوشه data اگر وجود نداشته باشد
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

DB_URL = f"sqlite:///{DB_PATH.as_posix()}"
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


def get_db():
    """Dependency برای FastAPI – یک Session جدید می‌سازد و در نهایت می‌بندد."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()