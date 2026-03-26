import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand
from decouple import config

from src.bot.handlers import common, news, settings, subscriptions
from src.bot.middlewares.error_handler import IgnoreMessageNotModifiedMiddleware

BOT_COMMANDS = [
    BotCommand(command="start",         description="Главное меню"),
    BotCommand(command="news",          description="Получить новости"),
    BotCommand(command="subscriptions", description="Управление подписками"),
    BotCommand(command="settings",      description="Настройки"),
    BotCommand(command="help",          description="Помощь"),
]


async def main():
    bot = Bot(
        token=config("TELEGRAM_BOT_TOKEN"),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.update.middleware(IgnoreMessageNotModifiedMiddleware())

    dp.include_routers(
        common.router,
        news.router,
        subscriptions.router,
        settings.router,
    )

    await bot.set_my_commands(BOT_COMMANDS)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())