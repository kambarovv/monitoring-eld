import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
from handlers import router
from monitor import check_all_drivers
from database import init_db, AsyncSessionLocal, Settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

scheduler = None

async def reschedule_check(bot: Bot, interval_minutes: int):
    """Reschedule the HOS check job with a new interval"""
    global scheduler
    if scheduler and scheduler.get_job("eld_monitor"):
        scheduler.remove_job("eld_monitor")
    scheduler.add_job(
        check_all_drivers,
        trigger="interval",
        minutes=interval_minutes,
        args=[bot],
        id="eld_monitor",
        replace_existing=True
    )
    logger.info(f"Rescheduled HOS check every {interval_minutes} minute(s)")

async def main():
    global scheduler

    await init_db()
    logger.info("Database initialized")

    # Read check interval from DB
    async with AsyncSessionLocal() as session:
        obj = await session.get(Settings, "check_interval_min")
        check_interval = int(obj.value) if obj else 1

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        check_all_drivers,
        trigger="interval",
        minutes=check_interval,
        args=[bot],
        id="eld_monitor",
        replace_existing=True
    )
    scheduler.start()
    logger.info(f"Scheduler started — checking drivers every {check_interval} minute(s)")

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
