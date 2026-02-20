from __future__ import annotations

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import mark_notified, was_notified


async def send_once(bot: Bot, session: AsyncSession, tg_id: int, kind: str, dedupe: str, text: str) -> None:
    if await was_notified(session, tg_id, kind, dedupe):
        return
    await bot.send_message(tg_id, text)
    await mark_notified(session, tg_id, kind, dedupe)
