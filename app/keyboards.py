from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👥 Стать частью команды"), KeyboardButton(text="📖 Узнать больше")],
        [KeyboardButton(text="⚠️ Сообщить о проблеме"), KeyboardButton(text="🛠 Поддержка")],
    ],
    resize_keyboard=True
)
