from datetime import timedelta

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.core.time import utc_now
from app.db.base import Base
from app.db.models import Plan, Subscription, User
from app.services.subscriptions import apply_payment_success


@pytest.mark.asyncio
async def test_apply_payment_success_transitions() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    async with sessionmaker() as session:
        user = User(tg_id=1, username="u", referral_code="abc", created_at=utc_now())
        session.add(user)
        await session.flush()
        plan = Plan(code="m1", title="m1", price_usdt=29, interval_days=30, provider_interval_code="30")
        session.add(plan)
        await session.flush()
        sub = Subscription(user_id=user.id, plan_id=plan.id, status="pending_payment", provider="nowpayments")
        session.add(sub)
        await session.commit()

        updated = await apply_payment_success(session, "nowpayments", "p1", "1:m1", 29, "usdt")
        assert updated.status == "active"
        assert updated.current_period_end is not None
        assert updated.current_period_end > utc_now() + timedelta(days=29)
