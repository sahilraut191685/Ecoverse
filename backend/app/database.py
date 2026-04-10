"""
EcoVerse Backend - Database Setup (SQLite + SQLAlchemy)
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

#  Use SQLite instead of PostgreSQL
DATABASE_URL = "sqlite:///./test.db"

#  Engine for SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

#  Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


#  Base model
class Base(DeclarativeBase):
    pass


#  Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




        
        
        