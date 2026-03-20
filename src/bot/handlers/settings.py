from aiogram import Router, types, F
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.db.models import User, Source
from src.bot import keyboards

router = Router()

async def get_settings_text(user: User, db_session: AsyncSession) -> str:
    default_source_name = "Все источники"
    if user.default_source_id:
        source_stmt = select(Source).where(Source.id == user.default_source_id)
        source = (await db_session.execute(source_stmt)).scalar_one_or_none()
        if source:
            default_source_name = source.name

    return (
        "<b>Настройки</b>\n\n"
        f"Источник по умолчанию: <b>{default_source_name}</b>\n"
        f"Новостей за раз: <b>{user.page_size}</b>\n\n"
        "Выберите, что вы хотите изменить:"
    )

@router.callback_query(F.data == "open_settings")
@router.message(Command("settings"))
@router.message(F.text == "Параметры")
async def settings_handler(event: types.Message | types.CallbackQuery, db_session: AsyncSession, user: User, edit: bool = None):
    text = await get_settings_text(user, db_session)
    kb = keyboards.get_settings_keyboard()

    if isinstance(event, types.CallbackQuery):
        try:
            await event.message.edit_text(text, reply_markup=kb)
            await event.answer()
        except Exception:
            await event.message.answer(text, reply_markup=kb)
            await event.answer()
    else:
        await event.answer(text, reply_markup=kb)
        try:
            await event.delete()
        except Exception:
            pass

@router.callback_query(F.data == "set_news_limit")
async def choose_limit(callback: types.CallbackQuery):

    await callback.message.edit_text(
        "Выберите количество новостей, которое будет выводиться по команде /news:",
        reply_markup=keyboards.get_limit_keyboard()
    )

@router.callback_query(F.data.startswith("save_limit_"))
async def save_limit(callback: types.CallbackQuery, db_session: AsyncSession, user: User):
    limit = int(callback.data.split("_")[-1])
    user.page_size = limit
    await db_session.commit()

    await callback.answer(f"Лимит обновлен: {limit}")

    text = await get_settings_text(user, db_session)
    await callback.message.edit_text(text, reply_markup=keyboards.get_settings_keyboard())

@router.callback_query(F.data == "set_default_source")
async def choose_default_source(callback: types.CallbackQuery, db_session: AsyncSession):
    sources = (await db_session.execute(select(Source))).scalars().all()

    await callback.message.edit_text(
        "Выберите источник, который будет использоваться по умолчанию:",
        reply_markup=keyboards.get_sources_keyboard(sources)
    )

@router.callback_query(F.data.startswith("save_default_source_"))
async def save_default_source(callback: types.CallbackQuery, db_session: AsyncSession, user: User):
    source_id = int(callback.data.split("_")[-1])
    user.default_source_id = source_id if source_id != 0 else None
    await db_session.commit()

    await callback.answer("Источник обновлен")

    text = await get_settings_text(user, db_session)
    await callback.message.edit_text(text, reply_markup=keyboards.get_settings_keyboard())
