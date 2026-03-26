import asyncio
from src.tasks.celery import app
from src.services.new_service import NewsService
from src.db.base import async_session
from aiogram import Bot
from decouple import config
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from sqlalchemy import select
from src.db.models import Article, User, Subscription
from urllib.parse import urlparse
import datetime
from src.parser.kommersant import KommersantParser
from src.parser.cnbc import CNBCParser
from src.parser.bloomberg import BloombergParser
from sqlalchemy.orm import selectinload

PARSERS = [KommersantParser, BloombergParser, CNBCParser]


async def _async_parse_job():
    async with async_session() as session:
        news_service = NewsService(session)
        for parser_class in PARSERS:
            parser = parser_class()
            articles = await parser.parse()
            if articles:
                await news_service.save_articles(articles, parser)


@app.task(name="src.tasks.worker.run_parse_task")
def run_parse_task():
    asyncio.run(_async_parse_job())


@app.task(name="src.tasks.worker.broadcast_article_task")
def broadcast_article_task(article_id: int):
    asyncio.run(_async_broadcast(article_id))


async def _async_broadcast(article_id: int):
    bot = Bot(token=config("TELEGRAM_BOT_TOKEN"), default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    try:
        async with async_session() as session:
            result = await session.execute(
                select(Article)
                .where(Article.id == article_id)
                .options(selectinload(Article.source))
            )
            article = result.scalar_one_or_none()
            if not article:
                return

            users = await session.execute(
                select(User)
                .join(Subscription)
                .where(Subscription.source_id == article.source_id)
            )
            users = users.scalars().all()

            domain = urlparse(article.url).netloc.replace("www.", "")
            now_str = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            pub_time = article.published_at.strftime("%H:%M") if article.published_at else now_str[-5:]

            text = (
                f"<code>{pub_time}</code>\n"
                f"<b>{article.title}</b>\n\n"
                f"<a href='{article.url}'>{domain.lower()}</a>"
            )

            for u in users:
                try:
                    await bot.send_message(chat_id=u.tg_id, text=text, disable_web_page_preview=True)
                except Exception as e:
                    print(f"Broadcast error for {u.tg_id}: {e}")
    finally:
        await bot.session.close()