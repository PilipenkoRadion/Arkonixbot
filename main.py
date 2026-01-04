import asyncio
from aiogram import Bot, Dispatcher
from app.database import db_start

from app.handlers import router
from config import TOKEN



async def main():
    await db_start()  # ✅ Сначала БД
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)  #


if __name__ == '__main__':
    try:
        asyncio.run(main()) 
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped!")       