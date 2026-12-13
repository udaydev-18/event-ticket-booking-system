from sqlalchemy import create_engine


def create_db_engine(database_url):
    return create_engine(database_url)
