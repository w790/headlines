import asyncio
from decouple import config
from aiogram import Bot
from src.tasks.base_app import celery_app
from src.db.base import async_session
from src.core.logger import setup_logging, get_logger
from src.services.news_service import NewsService

from src.parser.kommersant import KommersantParser
from src.parser.cnbc import CnbcParser
from src.parser.bloomberg import BloombergParser

setup_logging()
logger = get_logger("worker")

PARSERS_MAP = {
    "kommersant.ru": KommersantParser,
    "bloomberg.com": BloombergParser,
    "cnbc.com": CnbcParser,
}

@celery_app.task(name="src.tasks.worker.run_parse_task")
def run_parse_task():

    for source_id in PARSERS_MAP.keys():
        process_source_task.delay(source_id)

@celery_app.task(name="src.tasks.worker.process_source_task")
def process_source_task(source_id: str):

    asyncio.run(execute_source_parsing(source_id))

async def execute_source_parsing(source_id: str):

    bot_token = config("TELEGRAM_BOT_TOKEN", default="")
    bot = Bot(token=bot_token)

    parser_cls = PARSERS_MAP.get(source_id)
    if not parser_cls:
        logger.error(f"Неизвестный источник: {source_id}")
        return

    parser = parser_cls()

    async with async_session() as session:
        service = NewsService(session, bot)
        await service.update_source(parser)

    await bot.session.close()

@celery_app.task(name="src.tasks.worker.broadcast_article_task")
def broadcast_article_task(article_id: int, source_name: str):

    asyncio.run(execute_broadcast(article_id, source_name))

async def execute_broadcast(article_id: int, source_name: str):

    bot_token = config("TELEGRAM_BOT_TOKEN", default="")
    bot = Bot(token=bot_token)

    async with async_session() as session:
        service = NewsService(session, bot)
        article = await service.get_article_by_id(article_id)
        if article:
            sent = await service._broadcast_single_article(article, source_name)
            if sent:
                article.is_sent = True
                await session.commit()

    await bot.session.close()
