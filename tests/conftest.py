import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("REQUIRE_AUTH", "false")

from app.db import Base, get_db  # noqa: E402
from app.deps import generate_api_key  # noqa: E402
from app.main import app  # noqa: E402
from app.models import ApiKey  # noqa: E402


@pytest.fixture()
def db_engine():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


def _bind_test_engine(db_engine, TestingSessionLocal):
    import app.db as db_module

    db_module.engine = db_engine
    db_module.SessionLocal = TestingSessionLocal

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return override_get_db


@pytest.fixture()
def client(db_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    _bind_test_engine(db_engine, TestingSessionLocal)
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_client(db_engine):
    os.environ["REQUIRE_AUTH"] = "true"
    from app.config import get_settings

    get_settings.cache_clear()

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    _bind_test_engine(db_engine, TestingSessionLocal)

    db = TestingSessionLocal()
    plain, hashed = generate_api_key()
    db.add(ApiKey(name="test", key_hash=hashed))
    db.commit()
    db.close()

    with TestClient(app) as c:
        yield c, plain

    os.environ["REQUIRE_AUTH"] = "false"
    get_settings.cache_clear()
    app.dependency_overrides.clear()


@pytest.fixture()
def api_prefix():
    from app.config import get_settings

    return get_settings().api_prefix