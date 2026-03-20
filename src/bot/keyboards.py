from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

def get_main_menu():
    builder = InlineKeyboardBuilder()

    builder.row(types.InlineKeyboardButton(text="Новости", callback_data="get_news"))

    builder.row(
        types.InlineKeyboardButton(text="Источники", callback_data="manage_subs"),
        types.InlineKeyboardButton(text="Параметры", callback_data="open_settings")
    )

    builder.row(types.InlineKeyboardButton(
        text="Поддержка / Помощь",
        callback_data="show_help"
    ))

    return builder.as_markup()

def get_news_keyboard():

    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Обновить", callback_data="refresh_news"))

    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()

def get_settings_keyboard():

    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Сменить источник", callback_data="set_default_source"))
    builder.row(types.InlineKeyboardButton(text="Кол-во новостей", callback_data="set_news_limit"))

    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()

def get_limit_keyboard(limits=[3, 5, 10]):

    builder = InlineKeyboardBuilder()
    for n in limits:
        builder.add(types.InlineKeyboardButton(text=str(n), callback_data=f"save_limit_{n}"))

    builder.adjust(len(limits))
    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="open_settings"))
    return builder.as_markup()

def get_sources_keyboard(sources):

    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Все источники", callback_data="save_default_source_0"))

    for s in sources:
        builder.row(types.InlineKeyboardButton(text=s.name, callback_data=f"save_default_source_{s.id}"))

    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="open_settings"))
    return builder.as_markup()

def get_subscriptions_keyboard(sources, user_subs):

    builder = InlineKeyboardBuilder()

    for s in sources:

        status = "🟩" if s.id in user_subs else "⬜️"

        builder.row(types.InlineKeyboardButton(
            text=f"{s.name} {status}",
            callback_data=f"toggle_sub_{s.id}"
        ))

    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()

def get_help_keyboard():
    builder = InlineKeyboardBuilder()

    builder.row(types.InlineKeyboardButton(
        text="Назад",
        callback_data="back_to_main"
    ))
    return builder.as_markup()
