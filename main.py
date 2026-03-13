import logging
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import create_tables
from registration import router as register_router
from orders import router as orders_router
from payment import router as payment_router
from admin import router as admin_router


async def main():
    create_tables()

    bot = Bot(token=BOT_TOKEN)
    dp  = Dispatcher(storage=MemoryStorage())

    # Routerlar tartib muhim: register → orders → payment → admin
    dp.include_router(register_router)
    dp.include_router(orders_router)
    dp.include_router(payment_router)
    dp.include_router(admin_router)

    await bot.delete_webhook(drop_pending_updates=True)
    print("✅ Bot ishga tushdi")
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("⛔ Bot to'xtatildi")