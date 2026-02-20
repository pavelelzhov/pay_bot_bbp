from __future__ import annotations

from datetime import timedelta

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest

from app.core.time import utc_now


async def create_invite(bot: Bot, group_chat_id: int, user_tg_id: int) -> str:
    await bot.unban_chat_member(group_chat_id, user_tg_id, only_if_banned=False)
    invite = await bot.create_chat_invite_link(
        chat_id=group_chat_id,
        expire_date=utc_now() + timedelta(minutes=15),
        member_limit=1,
        creates_join_request=False,
    )
    return invite.invite_link


async def kick_member(bot: Bot, group_chat_id: int, user_tg_id: int) -> None:
    try:
        await bot.ban_chat_member(group_chat_id, user_tg_id)
        await bot.unban_chat_member(group_chat_id, user_tg_id)
    except TelegramBadRequest:
        return
