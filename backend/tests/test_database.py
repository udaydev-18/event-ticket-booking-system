from sqlalchemy import text
from app.database import create_db_engine


def test_database_connection():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            assert result.scalar() == 1
    finally:
        engine.dispose()
