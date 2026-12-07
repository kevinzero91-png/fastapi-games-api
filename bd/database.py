import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

base_dir = os.path.dirname(os.path.realpath(__file__))
sqlite_url = f"sqlite:///{os.path.join(base_dir, '..', 'games.sqlite')}"

# Usa PostgreSQL si existe DATABASE_URL (Render); si no, usa SQLite en local
database_url = os.getenv("DATABASE_URL", sqlite_url)

# Fuerza el driver psycopg2 en SQLAlchemy 2.1+
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)

if database_url.startswith("sqlite"):
    engine = create_engine(database_url, echo=True, connect_args={"check_same_thread": False})
else:
    engine = create_engine(database_url, echo=True)

Session = sessionmaker(bind=engine)
Base = declarative_base()