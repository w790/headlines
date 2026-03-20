from aiogram import Router, types, F
from aiogram.filters import Command
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.services.news_service import NewsService
from src.db.models import User                           
from src.bot import keyboards
from urllib.parse import urlparse
from aiogram.exceptions import TelegramBadRequest
from datetime import datetime

router = Router()

@router.message(Command("news"))
@router.message(F.text == "Новости")
@router.callback_query(F.data == "get_news")

async def get_news_handler(event: types.Message | types.CallbackQuery, db_session: AsyncSession, user: User, edit: bool = False):

    service = NewsService(db_session)

    if user.default_source_id:
        articles = await service.get_latest_news(source_id=user.default_source_id, limit=user.page_size)
    else:

        articles = await service.get_latest_news_grouped(limit_per_source=3)

    if not articles:
        text = "В базе пока нет новостей. Попробуйте позже."

        if edit and isinstance(event, types.CallbackQuery):
            await event.message.edit_text(text)
        else:
            await event.answer(text)
        return

    response_text = "<b>Последние новости:</b>\n\n"

    for art in articles:
        domain = urlparse(art.url).netloc.replace("www.", "")
        response_text += f"• {art.title} — <a href='{art.url}'>{domain}</a>\n\n"

    now = datetime.now().strftime("%H:%M:%S")
    response_text += f"<i>Последнее обновление: {now}</i>"

    if isinstance(event, types.CallbackQuery):
        try:
            await event.message.edit_text(
                response_text,
                disable_web_page_preview=True,
                reply_markup=keyboards.get_news_keyboard()
            )
            await event.answer("Обновлено")
        except TelegramBadRequest as e:
            if "message is not modified" in str(e).lower():
                await event.answer("Новых новостей пока нет")
            else:
                await event.message.answer(
                    response_text,
                    disable_web_page_preview=True,
                    reply_markup=keyboards.get_news_keyboard()
                )
                await event.answer()
    else:
        await event.answer(
            response_text,
            disable_web_page_preview=True,
            reply_markup=keyboards.get_news_keyboard()
        )
        try:
            await event.delete()
        except Exception:
            pass

@router.callback_query(F.data == "refresh_news")
async def refresh_news_callback(callback: types.CallbackQuery, db_session: AsyncSession, user: User):

    await get_news_handler(callback, db_session, user, edit=True)
