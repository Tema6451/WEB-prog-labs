from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import User


from sqlalchemy.orm import Session as SASession

TEST_DB_NAME = "app_db_test"

admin_url = settings.database_url.rsplit("/", 1)[0] + "/postgres"
test_url = settings.database_url.rsplit("/", 1)[0] + "/" + TEST_DB_NAME

admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
with admin_engine.connect() as conn:
    exists = conn.execute(
        text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": TEST_DB_NAME}
    ).scalar()
    if not exists:
        conn.execute(text(f'CREATE DATABASE {TEST_DB_NAME}'))
admin_engine.dispose()

engine = create_engine(test_url, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db():
        new_session = SASession(bind=db_session.get_bind())
        try:
            yield new_session
        finally:
            new_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def existing_user(db_session: Session) -> User:
    user = User(name="Test User", email="test@example.com", age=25)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user