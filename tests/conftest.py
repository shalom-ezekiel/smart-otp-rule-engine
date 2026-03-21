from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import settings
from database import Base, get_db
from models.user import User
from services.auth import create_access_token, hash_password
from main import app

test_engine = create_async_engine(settings.database_url, echo=False)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

async def override_get_db():
    async with TestSessionLocal() as session:
        yield session

async def _setup_db():
    import models.otp
    import models.rule
    import models.user
    import models.webhook_log
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    # Create test user
    async with TestSessionLocal() as db:
        user = User(email="test@example.com", hashed_password=hash_password("password"))
        db.add(user)
        await db.commit()

async def _teardown_db():
    # Only disposing, leaving tables intact
    await test_engine.dispose()

@pytest.fixture(scope="session")
def client():
    asyncio.get_event_loop().run_until_complete(_setup_db())
    app.dependency_overrides[get_db] = override_get_db

    # Generate token for test user (id=1)
    token = create_access_token(user_id=1, email="test@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app, headers=headers) as c:
        yield c

    app.dependency_overrides.clear()
    asyncio.get_event_loop().run_until_complete(_teardown_db())

@pytest.fixture(autouse=True)
def mock_enqueue(monkeypatch):
    """Mock enqueue_otp_job so tests don't require Redis."""
    mock = AsyncMock()
    monkeypatch.setattr("routers.otp.enqueue_otp_job", mock)
    return mock
