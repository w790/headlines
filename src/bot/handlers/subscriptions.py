from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy import select

from src.db.base import async_session
from src.db.models import Source, Subscription
from src.bot.keyboards import get_subscriptions_keyboard
from src.services.user_service import UserService

router = Router()

SUBS_TEXT = (
    "<b>Конфигурация источников</b>\n"
    "Статус: 🟢 <b>Соединение установлено</b>\n"
    "─────────────────────────\n"
    "Выберите каналы для мониторинга:"
)


async def build_subs_keyboard(tg_id: int, session):
    user_service = UserService(session)
    user = await user_service.get_or_create_user(tg_id)
    sources = (await session.execute(select(Source))).scalars().all()
    user_subs = (await session.execute(
        select(Subscription.source_id).where(Subscription.user_id == user.id)
    )).scalars().all()
    return get_subscriptions_keyboard(sources, user_subs)


@router.message(Command("subscriptions"))
async def cmd_subscriptions(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass
    async with async_session() as session:
        markup = await build_subs_keyboard(message.from_user.id, session)
    await message.answer(text=SUBS_TEXT, reply_markup=markup)


@router.callback_query(F.data == "manage_subs")
async def show_subscriptions(callback: types.CallbackQuery):
    async with async_session() as session:
        markup = await build_subs_keyboard(callback.from_user.id, session)
    await callback.message.edit_text(text=SUBS_TEXT, reply_markup=markup)
    try:
        await callback.answer()
    except TelegramBadRequest:
        pass


@router.callback_query(F.data.startswith("toggle_"))
async def toggle_subscription(callback: types.CallbackQuery):
    source_id = int(callback.data.split("_")[1])

    async with async_session() as session:
        if not await session.get(Source, source_id):
            await callback.answer("Недопустимый источник", show_alert=True)
            return

        user_service = UserService(session)
        user = await user_service.get_or_create_user(callback.from_user.id)

        existing_sub = (await session.execute(
            select(Subscription).where(
                Subscription.user_id == user.id,
                Subscription.source_id == source_id,
            )
        )).scalar_one_or_none()

        if existing_sub:
            await session.delete(existing_sub)
        else:
            session.add(Subscription(user_id=user.id, source_id=source_id))

        await session.commit()

        markup = await build_subs_keyboard(callback.from_user.id, session)
        await callback.message.edit_text(text=SUBS_TEXT, reply_markup=markup)

    try:
        await callback.answer()
    except TelegramBadRequest:
        pass
