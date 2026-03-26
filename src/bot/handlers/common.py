from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from aiogram.exceptions import TelegramBadRequest
from aiogram import F
from decouple import config

from src.bot.keyboards import get_main_menu
from src.db.base import async_session
from src.services.user_service import UserService
from src.bot import keyboards

SUPPORT_HANDLE = config("SUPPORT_HANDLE", default="@Pavel_w790")

router = Router()

WELCOME_TEXT = (
    "Добро пожаловать, {name}.\n\n"
    "Система мониторинга <b>Headlines</b> готова к работе.\n"
    "Для управления используйте кнопки терминала ниже.\n\n"
    "Подписывайтесь на наш канал (https://t.me/headlines_for_traders)"
)


@router.message(CommandStart())
async def cmd_start(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass

    async with async_session() as session:
        user_service = UserService(session)
        await user_service.get_or_create_user(message.from_user.id, message.from_user.username)

    await message.answer(
        text=WELCOME_TEXT.format(name=message.from_user.first_name),
        reply_markup=get_main_menu(),
    )


@router.callback_query(F.data == "back_to_main")
async def back_to_main_menu(callback: types.CallbackQuery):
    await callback.message.edit_text(
        text=WELCOME_TEXT.format(name=callback.from_user.first_name),
        reply_markup=get_main_menu(),
        disable_web_page_preview=False,
    )
    await callback.answer()


@router.callback_query(F.data == "help")
@router.message(Command("help"))
async def help_handler(event: types.Message | types.CallbackQuery):
    help_text = (
        "<b>Поддержка Headlines</b>\n\n"
        "<b>Основные разделы:</b>\n"
        "• <b>НОВОСТИ</b> — актуальный поток рыночных данных.\n"
        "• <b>ИСТОЧНИКИ</b> — управление списком активных изданий.\n"
        "• <b>ПАРАМЕТРЫ</b> — настройка уведомлений и фильтров.\n\n"
        f"По вопросам: {SUPPORT_HANDLE}"
    )

    if isinstance(event, types.CallbackQuery):
        await event.message.edit_text(text=help_text, reply_markup=keyboards.get_help_keyboard())
        await event.answer()
    else:
        try:
            await event.delete()
        except Exception:
            pass
        await event.answer(text=help_text, reply_markup=keyboards.get_help_keyboard())