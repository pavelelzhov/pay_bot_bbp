from aiogram import Router
from aiogram.types import Message

router = Router()


@router.message(lambda m: m.text == "Тарифы")
async def plans(msg: Message) -> None:
    await msg.answer("m1: 29 USDT\nm3: 79 USDT\ny1: 249 USDT")


@router.message(lambda m: m.text == "Поддержка")
async def support(msg: Message) -> None:
    await msg.answer("Напишите @support")
