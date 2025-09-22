import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from .config import settings
from .handlers import router as handlers_router
from .scheduler import MonitorScheduler
from .init_db import init_db

async def main():
    await init_db()
    bot = Bot(token=settings.BOT_TOKEN, parse_mode="HTML")
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    dp.include_router(handlers_router)
    monitor = MonitorScheduler(bot)
    await monitor.load_existing()
    monitor.start()
    dp['scheduler'] = monitor
    try:
        await dp.start_polling(bot)
    finally:
        monitor.shutdown()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
