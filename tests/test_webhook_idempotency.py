import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.core.time import utc_now
from app.db.base import Base
from app.db.models import WebhookEvent
from app.db.repository import event_exists, persist_event


@pytest.mark.asyncio
async def test_event_idempotency() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    async with sessionmaker() as session:
        assert not await event_exists(session, "nowpayments", "ev1")
        await persist_event(session, "nowpayments", "ev1", "{}")
        await session.commit()
        assert await event_exists(session, "nowpayments", "ev1")
        session.add(WebhookEvent(provider="nowpayments", event_key="ev1", payload="{}", processed_at=utc_now()))
        with pytest.raises(Exception):
            await session.commit()
