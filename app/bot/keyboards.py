from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Купить VIP"), KeyboardButton(text="Моя подписка")],
            [KeyboardButton(text="Тарифы"), KeyboardButton(text="Поддержка")],
            [KeyboardButton(text="Реферальная ссылка")],
        ],
        resize_keyboard=True,
    )
