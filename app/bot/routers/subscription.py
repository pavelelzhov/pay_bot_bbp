from __future__ import annotations

from aiogram import Bot, Router
from aiogram.types import Message
from sqlalchemy import select

from app.core.config import get_settings
from app.core.time import to_msk
from app.db.models import Subscription, User
from app.db.session import AsyncSessionFactory
from app.services.access import create_invite

router = Router()


@router.message(lambda m: m.text == "Моя подписка")
async def my_subscription(msg: Message) -> None:
    async with AsyncSessionFactory() as session:
        user = await session.scalar(select(User).where(User.tg_id == msg.from_user.id))
        if user is None:
            await msg.answer("Нет данных")
            return
        sub = await session.scalar(select(Subscription).where(Subscription.user_id == user.id))
        if sub is None:
            await msg.answer("Подписка отсутствует")
            return
        until = to_msk(sub.current_period_end).strftime("%Y-%m-%d %H:%M") if sub.current_period_end else "-"
    await msg.answer(f"Статус: {sub.status}\nДо: {until}\nАвтопродление: {'ON' if sub.auto_renew else 'OFF'}")


@router.message(lambda m: m.text == "Реферальная ссылка")
async def referral_link(msg: Message) -> None:
    async with AsyncSessionFactory() as session:
        user = await session.scalar(select(User).where(User.tg_id == msg.from_user.id))
    if not user:
        await msg.answer("Сначала /start")
        return
    settings = get_settings()
    await msg.answer(f"https://t.me/{settings.bot_username}?start={user.referral_code}")


@router.message(lambda m: m.text and m.text.lower() == "get invite")
async def get_invite(msg: Message, bot: Bot) -> None:
    async with AsyncSessionFactory() as session:
        user = await session.scalar(select(User).where(User.tg_id == msg.from_user.id))
    if not user:
        return
    link = await create_invite(bot, get_settings().group_chat_id, user.tg_id)
    await msg.answer(link)
