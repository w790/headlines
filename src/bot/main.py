import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommand
from src.core.logger import setup_logging, get_logger
from src.db.base import async_session, engine
from src.bot.middlewares.db import DbSessionMiddleware
from src.bot.handlers import common, news, subscriptions, settings
from decouple import config

setup_logging()
logger = get_logger("bot")

TOKEN = config("TELEGRAM_BOT_TOKEN", default="")

async def on_startup(bot: Bot):

    commands = [
        BotCommand(command="start",         description="Главное меню"),
        BotCommand(command="news",          description="Получить новости"),
        BotCommand(command="subscriptions", description="Управление подписками"),
        BotCommand(command="settings",      description="Настройки"),
        BotCommand(command="help",          description="Помощь"),
    ]
    await bot.set_my_commands(commands)
    logger.info("Команды бота зарегистрированы в Menu.")

async def main():

    setup_logging()
    logger = get_logger("bot")

    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher()

    dp.startup.register(on_startup)

    dp.update.outer_middleware(DbSessionMiddleware(session_pool=async_session))

    dp.include_router(common.router)
    dp.include_router(news.router)
    dp.include_router(subscriptions.router)
    dp.include_router(settings.router)

    try:
        logger.info("Бот запущен. Нажмите Ctrl+C для остановки.")
        await dp.start_polling(bot)
    finally:
        await engine.dispose()                                 

if __name__ == "__main__":
    asyncio.run(main())
