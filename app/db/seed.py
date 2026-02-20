from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.db.models import Plan
from app.db.session import AsyncSessionFactory


async def seed_plans() -> None:
    settings = get_settings()
    defaults = {
        "m1": ("1 месяц", settings.plan_m1_price, 30),
        "m3": ("3 месяца", settings.plan_m3_price, 90),
        "y1": ("1 год", settings.plan_y1_price, 365),
    }
    async with AsyncSessionFactory() as session:
        for code, (title, price, interval) in defaults.items():
            plan = await session.scalar(select(Plan).where(Plan.code == code))
            if not plan:
                session.add(Plan(code=code, title=title, price_usdt=price, interval_days=interval, provider_interval_code=str(interval)))
            else:
                plan.title = title
                plan.price_usdt = price
                plan.interval_days = interval
                plan.provider_interval_code = str(interval)
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed_plans())
