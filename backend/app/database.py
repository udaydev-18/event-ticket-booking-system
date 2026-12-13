from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.models import Base


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'eventhub.db').as_posix()}"


def create_db_engine(database_url):
    engine = create_engine(database_url)

    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def init_db(engine):
    Base.metadata.create_all(bind=engine)


def create_session_factory(engine):
    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False
    )


engine = create_db_engine(DATABASE_URL)

SessionLocal = create_session_factory(engine)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
