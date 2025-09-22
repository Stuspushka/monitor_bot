import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from bot.models import Base
from bot.repositories import add_site, list_user_sites

DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture()
async def async_session():
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with AsyncSessionLocal() as session:
        yield session
    await engine.dispose()

@pytest.mark.asyncio
async def test_add_and_list(async_session):
    site = await add_site(async_session, user_id=123, url="http://example.com", interval_seconds=60)
    sites = await list_user_sites(async_session, 123)
    assert len(sites) == 1
    assert sites[0].url == "http://example.com"
