from aiogram import Router, types, F
from aiogram.filters import CommandStart, Command
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.models import User
from src.bot import keyboards
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

def get_start_text(name: str):
    return (
        f"<b>Добро пожаловать, {name}.</b>\n\n"
        "Система мониторинга <b>Headlines</b> готова к работе.\n"
        "Для управления используйте кнопки терминала ниже.\n\n"
        "Подписывайтесь на наш канал (https://t.me/headlines_for_traders)"
    )

@router.message(CommandStart())
async def cmd_start(message: types.Message, user: User):                             
    text = get_start_text(message.from_user.first_name)

    await message.answer(
        text,
        reply_markup=keyboards.get_main_menu()
    )
    try:
        await message.delete()
    except Exception:
        pass

@router.callback_query(F.data == "show_help")
@router.message(Command("help"))
@router.message(F.text == "Помощь")
@router.message(F.text == "Поддержка / Помощь")
async def help_handler(event: types.Message | types.CallbackQuery):
    help_text = (
        "<b>Поддержка Headlines</b>\n"
        "\n"
        "<b>Основные разделы:</b>\n"
        "• <b>НОВОСТИ</b> — актуальный поток рыночных данных.\n"
        "• <b>ИСТОЧНИКИ</b> — управление списком активных изданий.\n"
        "• <b>ПАРАМЕТРЫ</b> — настройка уведомлений и фильтров.\n\n"
        "Если возникли вопросы или предложения по работе агрегатора, пишите: @Pavel_w790"
    )

    if isinstance(event, types.CallbackQuery):
        await event.message.edit_text(
            text=help_text,
            parse_mode="HTML",
            reply_markup=keyboards.get_help_keyboard()
        )
        await event.answer()
    else:
        await event.answer(
            text=help_text,
            parse_mode="HTML",
            reply_markup=keyboards.get_help_keyboard()
        )
        try:
            await event.delete()
        except Exception:
            pass

@router.callback_query(F.data == "back_to_main")
async def back_to_main_handler(callback: types.CallbackQuery):
    text = get_start_text(callback.from_user.first_name)
    await callback.message.edit_text(
        text=text,
        reply_markup=keyboards.get_main_menu()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("close_"))
async def close_message_handler(callback: types.CallbackQuery):
    try:
        await callback.message.delete()
    except Exception:

        await callback.answer(
            "ACTION FAILED: MESSAGE PROTECTED OR EXPIRED",
            show_alert=True
        )

    await callback.answer()
