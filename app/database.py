from dotenv import dotenv_values
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker # produces independent sessions
settings = dotenv_values(".env")

database_name = settings["POSTGRES_DB"]
username = settings["POSTGRES_USER"]
password = settings["POSTGRES_PASSWORD"]

database_url = URL.create(
    "postgresql+psycopg",
    username=username,
    password=password,
    host="127.0.0.1",
    port=5432,
    database=database_name
)
engine = create_engine(database_url)
SessionLocal = sessionmaker(bind=engine)
class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
