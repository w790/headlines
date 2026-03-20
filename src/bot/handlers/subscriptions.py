from aiogram import Router, types, F
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.db.models import Source, Subscription, User
from src.bot import keyboards

router = Router()

@router.message(Command("subscriptions"))
@router.message(F.text == "Источники")
@router.callback_query(F.data == "manage_subs")

async def show_subscriptions(event: types.Message | types.CallbackQuery, db_session: AsyncSession, user: User, edit: bool = False):

    sources_result = await db_session.execute(select(Source))
    sources = sources_result.scalars().all()

    subs_stmt = select(Subscription.source_id).where(Subscription.user_id == user.id)
    user_subs = (await db_session.execute(subs_stmt)).scalars().all()

    text = (
        "<b>Конфигурация источников</b>\n"
        "Статус: 🟢 <b>Соединение установлено</b>\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "Выберите каналы для мониторинга:"
    )

    reply_markup = keyboards.get_subscriptions_keyboard(sources, list(user_subs))

    if isinstance(event, types.CallbackQuery):
        try:
            await event.message.edit_text(text, reply_markup=reply_markup, parse_mode="HTML")
            await event.answer()
        except Exception:
            await event.message.answer(text, reply_markup=reply_markup, parse_mode="HTML")
            await event.answer()
    else:
        await event.answer(text, reply_markup=reply_markup, parse_mode="HTML")
        try:
            await event.delete()
        except Exception:
            pass

@router.callback_query(F.data.startswith("toggle_sub_"))
async def toggle_subscription(callback: types.CallbackQuery, db_session: AsyncSession, user: User):
    source_id = int(callback.data.split("_")[-1])

    sub_stmt = select(Subscription).where(
        Subscription.user_id == user.id,
        Subscription.source_id == source_id
    )
    result = await db_session.execute(sub_stmt)
    sub = result.scalar_one_or_none()

    if sub:
        await db_session.delete(sub)
        ans_text = "Статус: Неактивный"
    else:
        new_sub = Subscription(user_id=user.id, source_id=source_id)
        db_session.add(new_sub)
        ans_text = "Статус: Активный"

    await db_session.commit()
    await callback.answer(ans_text)
    await show_subscriptions(callback, db_session, user, edit=True)
