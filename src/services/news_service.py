from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, insert
from src.db.models import Article, Source, Subscription, User
from src.parser.kommersant import KommersantParser
from src.parser.cnbc import CnbcParser
from src.parser.bloomberg import BloombergParser
from src.core.logger import get_logger
import asyncio

logger = get_logger(__name__)
from collections import defaultdict
import datetime
import difflib

import pymorphy3
import re

morph = pymorphy3.MorphAnalyzer()

STOP_WORDS = {"путешествие", "рецепт", "гороскоп", "здоровье"}
PRIORITY_WORDS = {"нефть", "рынок", "курс", "трамп", "газ", "забастовка"}

class NewsService:
    def __init__(self, session: AsyncSession, bot=None):
        self.session = session
        self.bot = bot
        self.parsers = [
            KommersantParser(),
            BloombergParser(),
            CnbcParser(),
        ]

    def _get_lemmas(self, text: str) -> set:

        words = re.findall(r'\w+', text.lower())

        lemmas = set()
        for word in words:

            p = morph.parse(word)[0]
            lemmas.add(p.normal_form)
        return lemmas

    async def update_all_sources(self):
        logger.info(f"🔄 Режим массового обновления ({len(self.parsers)} шт.)...")
        for parser in self.parsers:
            await self.update_source(parser)
        logger.info("✨ Все источники обработаны.")

    async def update_source(self, parser):

        try:
            source = (await self.session.execute(select(Source).where(Source.name == parser.domain))).scalar_one_or_none()
            if not source:
                logger.error(f"Источник {parser.domain} не найден в БД!")
                return

            logger.info(f"--- 📡 Источник: {parser.domain} ---")
            logger.info(f"ID источника: {source.id}")

            stmt_urls = select(Article.url).where(Article.source_id == source.id)
            res_urls = await self.session.execute(stmt_urls)
            existing_urls = set(res_urls.scalars().all())

            stmt_recent = (
                select(Article.title)
                .where(Article.source_id == source.id)
                .order_by(Article.published_at.desc())
                .limit(20)
            )
            recent_titles = (await self.session.execute(stmt_recent)).scalars().all()

            news_items = await parser.parse()
            new_count = 0
            skipped_count = 0

            for item in news_items:
                title_lemmas = self._get_lemmas(item['title'])

                if any(stop_word in title_lemmas for stop_word in STOP_WORDS):
                    skipped_count += 1
                    continue

                if item['url'] not in existing_urls:

                    is_duplicate = False
                    for recent_title in recent_titles:
                        similarity = difflib.SequenceMatcher(None, item['title'], recent_title).ratio()
                        if similarity > 0.85:
                            logger.warning(f"🚫 [{parser.domain}] Дубликат (сходство {similarity:.2f}): {item['title'][:50]}...")
                            is_duplicate = True
                            break

                    if is_duplicate:
                        skipped_count += 1
                        continue

                    article = Article(
                        title=item['title'],
                        url=item['url'],
                        source_id=source.id,
                        is_sent=False
                    )
                    self.session.add(article)
                    await self.session.flush()

                    logger.info(f"📥 [{parser.domain}] Сохранено: {article.title[:50]}...")
                    recent_titles.insert(0, item['title'])

                    from src.tasks.worker import broadcast_article_task
                    broadcast_article_task.delay(article.id, parser.domain)

                    existing_urls.add(item['url'])
                    new_count += 1

            await self.session.commit()
            logger.info(f"✅ {parser.domain}: добавлено {new_count}, пропущено {skipped_count}.")

        except Exception as e:
            logger.error(f"🔥 Ошибка при обновлении {parser.domain}: {e}")
            await self.session.rollback()

    async def _broadcast_single_article(self, article: Article, source_name: str) -> bool:

        stmt = (
            select(User.tg_id)
            .join(Subscription, Subscription.user_id == User.id)
            .join(Source, Source.id == Subscription.source_id)
            .where(Source.name == source_name)
        )
        res = await self.session.execute(stmt)
        tg_ids = res.scalars().all()

        if not tg_ids:
            return False

        current_time = datetime.datetime.now().strftime("%H:%M")
        text = (
            f"<code>{source_name.upper()}</code> | <code>{current_time}</code>\n"
            f"{article.title}\n\n"
            f"<a href='{article.url}'>{source_name.lower()}</a>"
        )

        sent_to_at_least_one = False
        from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter

        for tg_id in tg_ids:
            try:
                await self.bot.send_message(tg_id, text, parse_mode="HTML", disable_web_page_preview=True)
                sent_to_at_least_one = True
                await asyncio.sleep(0.05)
            except TelegramForbiddenError:
                logger.warning(f"🚫 Пользователь {tg_id} заблокировал бота.")
            except TelegramRetryAfter as e:
                logger.warning(f"⏳ RetryAfter {e.retry_after} сек для {tg_id}")
                await asyncio.sleep(e.retry_after)
            except Exception as e:
                logger.error(f"❌ Ошибка отправки {tg_id}: {e}")

        return sent_to_at_least_one

    async def broadcast_new_articles(self):

        if not self.bot:
            logger.warning("Бот не инициализирован.")
            return
        logger.info("🔍 Поиск новостей для рассылки...")
        stmt = (
            select(Article.id, Article.title, Article.url, User.tg_id, Source.name)
            .join(Source, Article.source_id == Source.id)
            .join(Subscription, Subscription.source_id == Source.id)
            .join(User, User.id == Subscription.user_id)
            .where(Article.is_sent == False)
        )

        res = await self.session.execute(stmt)
        results = res.all()

        if not results:
            logger.info("📭 Нет новых новостей.")
            return

        logger.info(f"📦 Рассылка {len(results)} новостей...")
        to_send = defaultdict(list)
        for a_id, title, url, tg_id, s_name in results:
            to_send[(a_id, title, url, s_name)].append(tg_id)

        sent_ids = set()
        for (a_id, title, url, s_name), tg_ids in to_send.items():

            current_time = datetime.datetime.now().strftime("%H:%M")

            text = (
                f"<code>{s_name.upper()}</code> | <code>{current_time}</code>\n"
                f"{title}\n\n"
                f"<a href='{url}'>{s_name.lower()}</a>"                        
            )

            for tg_id in tg_ids:
                try:
                    await self.bot.send_message(tg_id, text, parse_mode="HTML", disable_web_page_preview=True)
                    sent_ids.add(a_id)
                    await asyncio.sleep(0.05)
                except Exception as e:
                    logger.error(f"❌ Ошибка отправки {tg_id}: {e}")

        if sent_ids:
            u_stmt = update(Article).where(Article.id.in_(list(sent_ids))).values(is_sent=True)
            await self.session.execute(u_stmt)
            await self.session.commit()
            logger.info(f"✅ Рассылка завершена. Помечено: {len(sent_ids)}")

    async def get_latest_news_grouped(self, limit_per_source: int = 3):

        subquery = (
            select(
                Article,
                func.row_number().over(
                    partition_by=Article.source_id,
                    order_by=Article.published_at.desc()
                ).label("rn")
            )
        ).subquery()

        stmt = (
            select(Article)
            .from_statement(
                select(subquery).where(subquery.c.rn <= limit_per_source)
            )
        )

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_article_by_id(self, article_id: int):

        stmt = select(Article).where(Article.id == article_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_latest_news(self, source_id: int = None, limit: int = 5):

        query = select(Article).order_by(Article.published_at.desc()).limit(limit)
        if source_id:
            query = query.where(Article.source_id == source_id)

        result = await self.session.execute(query)
        return result.scalars().all()
