import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import URL

load_dotenv()

DB_CONFIG = {
    "studentmanagement": {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "database": os.getenv("DB1_NAME"),
        "username": os.getenv("DB1_USER"),
        "password": os.getenv("DB1_PASSWORD"),
    },
    "studentmanagement2": {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "database": os.getenv("DB2_NAME"),
        "username": os.getenv("DB2_USER"),
        "password": os.getenv("DB2_PASSWORD"),
    },
    "department1": {
    "host": os.getenv("DEPT_DB_HOST"),
    "port": os.getenv("DEPT_DB_PORT"),
    "database": os.getenv("DEPT1_NAME"),
    "username": os.getenv("DEPT_DB_USER"),
    "password": os.getenv("DEPT_DB_PASSWORD"),
    },

    "department2": {
    "host": os.getenv("DEPT_DB_HOST"),
    "port": os.getenv("DEPT_DB_PORT"),
    "database": os.getenv("DEPT2_NAME"),
    "username": os.getenv("DEPT_DB_USER"),
    "password": os.getenv("DEPT_DB_PASSWORD"),
    },
}

def create_database_engine(database_key):
    config = DB_CONFIG[database_key]

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=config["username"],
        password=config["password"],
        host=config["host"],
        port=int(config["port"]),
        database=config["database"],
    )

    return create_engine(database_url)

def get_session_factory(database_key):
    engine = create_database_engine(database_key)

    return sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

# Keep the existing database as the default for current API dependencies
engine = create_database_engine("studentmanagement")
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
