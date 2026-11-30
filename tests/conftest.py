import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.models import InventoryItem, Product, User
from app.db.session import get_session
from app.main import create_app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def session() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    db.add(
        User(
            email="admin@moletto.cl",
            name="Admin",
            hashed_password=hash_password("moletto123"),
            role="admin",
        )
    )
    db.add(
        Product(
            id="mu-16",
            slug="calcetin-ski-mujer",
            name="Calcetín ski",
            audience="mujer",
            group_name="Calcetines",
            type_name="Ski",
            price=8990,
            compare_at=11990,
            colors='["Rosa"]',
            sizes='["35-41"]',
            image="/products/ski-rosa-h.jpg",
        )
    )
    db.add(InventoryItem(product_id="mu-16", size="35-41", color="Rosa", quantity=5))
    db.commit()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(session: Session) -> Generator[TestClient, None, None]:
    app = create_app(seed=False)

    def override() -> Generator[Session, None, None]:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise

    app.dependency_overrides[get_session] = override
    with TestClient(app) as test_client:
        yield test_client
