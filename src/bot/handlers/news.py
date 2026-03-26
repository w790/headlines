from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy import select
from datetime import datetime
from urllib.parse import urlparse

from src.bot.keyboards import get_back_keyboard, get_news_keyboard
from src.db.base import async_session
from src.db.models import Article
from src.services.user_service import UserService

router = Router()


async def build_news_content(tg_id: int, username: str = None):
    async with async_session() as session:
        user_service = UserService(session)
        user = await user_service.get_or_create_user(tg_id, username)

        stmt = select(Article)
        if user.default_source_id:
            stmt = stmt.where(Article.source_id == user.default_source_id)
        stmt = stmt.order_by(Article.id.desc()).limit(user.page_size)

        articles = (await session.execute(stmt)).scalars().all()

    if not articles:
        return "🤷‍♂️ Пока новостей нет.", get_back_keyboard()

    text = f"📰 <b>Последние {user.page_size} новостей:</b>\n\n"
    for article in articles:
        domain = urlparse(article.url).netloc.replace("www.", "")
        text += f"• {article.title} — <a href='{article.url}'>{domain}</a>\n\n"
    text += f"<i>Последнее обновление: {datetime.now().strftime('%H:%M:%S')}</i>"
    return text, get_news_keyboard()


@router.message(Command("news"))
async def cmd_news(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass
    text, markup = await build_news_content(message.from_user.id, message.from_user.username)
    await message.answer(text=text, reply_markup=markup, disable_web_page_preview=True)


@router.callback_query(F.data == "last_news")
async def show_last_news(callback: types.CallbackQuery):
    text, markup = await build_news_content(callback.from_user.id)
    try:
        await callback.message.edit_text(text=text, reply_markup=markup, disable_web_page_preview=True)
        await callback.answer()
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            await callback.answer("Новых новостей пока нет")
        else:
            raise
