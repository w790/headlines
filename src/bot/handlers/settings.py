from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.base import async_session
from src.db.models import Source, User
from src.bot.keyboards import get_settings_keyboard, get_limit_keyboard, get_sources_keyboard
from src.services.user_service import UserService

router = Router()

ALLOWED_LIMITS = [3, 5, 10]


async def get_settings_text(user: User, session: AsyncSession) -> str:
    default_source_name = "Все источники"
    if user.default_source_id:
        source = await session.get(Source, user.default_source_id)
        if source:
            default_source_name = source.name

    return (
        "<b>Настройки</b>\n\n"
        f"Источник по умолчанию: <b>{default_source_name}</b>\n"
        f"Новостей за раз: <b>{user.page_size}</b>\n\n"
        "Выберите, что вы хотите изменить:"
    )


@router.message(Command("settings"))
async def cmd_settings(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass
    async with async_session() as session:
        user = await UserService(session).get_or_create_user(message.from_user.id)
        text = await get_settings_text(user, session)
    await message.answer(text=text, reply_markup=get_settings_keyboard())


@router.callback_query(F.data == "settings")
async def show_settings(callback: types.CallbackQuery):
    async with async_session() as session:
        user = await UserService(session).get_or_create_user(callback.from_user.id)
        text = await get_settings_text(user, session)
        await callback.message.edit_text(text, reply_markup=get_settings_keyboard())
    try:
        await callback.answer()
    except TelegramBadRequest:
        pass


@router.callback_query(F.data == "set_news_limit")
async def choose_limit(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Выберите количество новостей, которое будет выводиться по кнопке Новости:",
        reply_markup=get_limit_keyboard(),
    )
    try:
        await callback.answer()
    except TelegramBadRequest:
        pass


@router.callback_query(F.data.startswith("save_limit_"))
async def save_limit(callback: types.CallbackQuery):
    limit = int(callback.data.split("_")[-1])

    if limit not in ALLOWED_LIMITS:
        await callback.answer("Недопустимый лимит", show_alert=True)
        return

    async with async_session() as session:
        user = await UserService(session).get_or_create_user(callback.from_user.id)
        user.page_size = limit
        await session.commit()
        await show_settings(callback)

    try:
        await callback.answer(f"Лимит обновлен: {limit}")
    except TelegramBadRequest:
        pass


@router.callback_query(F.data == "set_default_source")
async def choose_default_source(callback: types.CallbackQuery):
    async with async_session() as session:
        sources = (await session.execute(select(Source))).scalars().all()
        await callback.message.edit_text(
            "Выберите источник, который будет использоваться по умолчанию:",
            reply_markup=get_sources_keyboard(sources),
        )
    try:
        await callback.answer()
    except TelegramBadRequest:
        pass


@router.callback_query(F.data.startswith("save_default_source_"))
async def save_default_source(callback: types.CallbackQuery):
    source_id = int(callback.data.split("_")[-1])

    async with async_session() as session:
        if source_id != 0 and not await session.get(Source, source_id):
            await callback.answer("Недопустимый источник", show_alert=True)
            return

        user = await UserService(session).get_or_create_user(callback.from_user.id)
        user.default_source_id = source_id if source_id != 0 else None
        await session.commit()
        await show_settings(callback)

    try:
        await callback.answer("Источник обновлен")
    except TelegramBadRequest:
        pass