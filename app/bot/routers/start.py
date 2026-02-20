from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.filters.command import CommandObject
from aiogram.types import Message

from app.bot.keyboards import main_menu
from app.db.repository import get_or_create_user
from app.db.session import AsyncSessionFactory
from app.services.referrals import parse_start_ref

router = Router()


@router.message(CommandStart())
async def start_cmd(msg: Message, command: CommandObject) -> None:
    ref = parse_start_ref(command.args)
    async with AsyncSessionFactory() as session:
        await get_or_create_user(session, msg.from_user.id, msg.from_user.username, ref)
        await session.commit()
    await msg.answer("Добро пожаловать в VIP бот", reply_markup=main_menu())
