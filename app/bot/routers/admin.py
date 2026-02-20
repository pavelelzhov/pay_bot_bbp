from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.core.config import get_settings

router = Router()


@router.message(Command("admin"))
async def admin(msg: Message) -> None:
    if msg.from_user.id not in get_settings().admin_ids:
        return
    await msg.answer("Admin dashboard")


@router.message(Command("user"))
async def user_cmd(msg: Message) -> None:
    if msg.from_user.id not in get_settings().admin_ids:
        return
    await msg.answer("User tools")


@router.message(Command("refstats"))
async def refstats(msg: Message) -> None:
    if msg.from_user.id not in get_settings().admin_ids:
        return
    await msg.answer("Referral stats")
