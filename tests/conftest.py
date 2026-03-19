"""
Shared test fixtures using the main PostgreSQL database.

Tables are created before the test session, but are NOT dropped afterwards
as you requested to use the main database. 
"""
from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from config import settings
from database import Base, get_db
from main import app

# Test engine — points at the main database_url

test_engine = create_async_engine(settings.database_url, echo=False)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


async def _setup_db():
    import models.otp  
    import models.rule  
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def _teardown_db():
    # dispose the connection pool, does not drop the data
    await test_engine.dispose()


@pytest.fixture(scope="session")
def client():
    """Return a TestClient backed by the PostgreSQL database."""
    asyncio.get_event_loop().run_until_complete(_setup_db())

    app.dependency_overrides[get_db] = override_get_db
    headers = {"X-API-Key": settings.api_key}

    with TestClient(app, headers=headers) as c:
        yield c

    app.dependency_overrides.clear()
    asyncio.get_event_loop().run_until_complete(_teardown_db())
