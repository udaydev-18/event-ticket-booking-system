from sqlalchemy import text, inspect
from sqlalchemy.orm import Session

from app.database import create_db_engine
from app.models import User


def test_database_connection():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            assert result.scalar() == 1
    finally:
        engine.dispose()


def test_initialize_database():
    from app.database import init_db

    engine = create_db_engine("sqlite:///:memory:")

    try:
        init_db(engine)

        tables = inspect(engine).get_table_names()

        assert "users" in tables
        assert "events" in tables
        assert "bookings" in tables
    finally:
        engine.dispose()


def test_create_database_session():
    from app.database import create_session_factory

    engine = create_db_engine("sqlite:///:memory:")

    try:
        session_factory = create_session_factory(engine)

        with session_factory() as session:
            assert isinstance(session, Session)

            result = session.execute(text("SELECT 1"))
            assert result.scalar() == 1
    finally:
        engine.dispose()


def test_database_persistence(tmp_path):
    from app.database import init_db

    database_file = tmp_path / "test_eventhub.db"
    database_url = f"sqlite:///{database_file.as_posix()}"

    engine = create_db_engine(database_url)

    try:
        init_db(engine)

        with Session(engine) as session:
            user = User(
                name="Persistent User",
                email="persistent@example.com",
                password_hash="test_hash"
            )

            session.add(user)
            session.commit()
    finally:
        engine.dispose()

    new_engine = create_db_engine(database_url)

    try:
        with Session(new_engine) as session:
            user = session.query(User).filter_by(
                email="persistent@example.com"
            ).first()

            assert user is not None
            assert user.name == "Persistent User"
    finally:
        new_engine.dispose()


def test_initialize_database_twice():
    from app.database import init_db

    engine = create_db_engine("sqlite:///:memory:")

    try:
        init_db(engine)

        with Session(engine) as session:
            user = User(
                name="Existing User",
                email="existing@example.com",
                password_hash="test_hash"
            )

            session.add(user)
            session.commit()

        init_db(engine)

        with Session(engine) as session:
            assert session.query(User).count() == 1
    finally:
        engine.dispose()
