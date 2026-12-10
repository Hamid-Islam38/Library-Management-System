
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()
MYSQL_DATABASE_URL="postgresql+psycopg2://library_db10_user:vl1JvtHFQkbGgnbyEi46grVBbKyff6pm@dpg-dcd53u0u01pc738ebccg-a.oregon-postgres.render.com/library_db10"
DATABASE_URL = (
    os.getenv("DATABASE_URL")
    or os.getenv("MYSQL_DATABASE_URL")
    or MYSQL_DATABASE_URL
)

if not DATABASE_URL:
    raise ValueError("Database URL is missing!")

# PostgreSQL URL compatibility for Render
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg://", 1
    )
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
