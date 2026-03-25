import asyncio
import logging
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher

from database.models import init_db
from handlers import start, tasks, timer, reports

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Check your .env file.")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Runs once when the bot starts — initialize database."""
    await init_db()
    logger.info("Database initialized")
    me = await bot.get_me()
    logger.info("Bot started: @%s", me.username)


async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # register routers
    dp.include_router(start.router)
    dp.include_router(tasks.router)
    dp.include_router(timer.router)
    dp.include_router(reports.router)

    dp.startup.register(on_startup)

    # drop pending updates and start polling
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
