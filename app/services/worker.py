from __future__ import annotations

import asyncio

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.time import utc_now
from app.db.models import Subscription, SubscriptionStatus, User
from app.db.session import AsyncSessionFactory
from app.services.access import kick_member
from app.services.notifications import send_once


async def tick() -> None:
    settings = get_settings()
    bot = Bot(settings.bot_token)
    async with AsyncSessionFactory() as session:
        subs = (await session.scalars(select(Subscription))).all()
        now = utc_now()
        for sub in subs:
            user = await session.get(User, sub.user_id)
            if user is None:
                continue
            if sub.status == SubscriptionStatus.grace.value and sub.grace_until:
                left = (sub.grace_until - now).total_seconds()
                if left <= 0:
                    await kick_member(bot, settings.group_chat_id, user.tg_id)
                    sub.status = SubscriptionStatus.expired.value
                    await send_once(bot, session, user.tg_id, "expired", str(sub.id), "Подписка истекла, доступ удален")
                elif left <= 3600:
                    await send_once(bot, session, user.tg_id, "grace_1h", str(sub.id), "До конца grace-периода 1 час")
                elif left <= 86400:
                    await send_once(bot, session, user.tg_id, "grace_24h", str(sub.id), "До конца grace-периода 24 часа")
        await session.commit()


async def run_worker() -> None:
    setup_logging()
    scheduler = AsyncIOScheduler()
    scheduler.add_job(tick, "interval", minutes=5)
    scheduler.start()
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(run_worker())
