from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import types


def get_main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="Новости", callback_data="last_news")
    builder.button(text="Источники", callback_data="manage_subs")
    builder.button(text="Параметры", callback_data="settings")
    builder.button(text="Поддержка / Помощь", callback_data="help")
    builder.adjust(1, 2, 1)
    return builder.as_markup()


def get_back_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data="back_to_main")
    return builder.as_markup()


def get_settings_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Сменить источник", callback_data="set_default_source")
    builder.button(text="Кол-во новостей", callback_data="set_news_limit")
    builder.button(text="Назад", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()


def get_limit_keyboard(limits=(3, 5, 10)):
    builder = InlineKeyboardBuilder()
    for n in limits:
        builder.button(text=str(n), callback_data=f"save_limit_{n}")
    builder.button(text="Назад", callback_data="settings")
    builder.adjust(len(limits), 1)
    return builder.as_markup()


def get_sources_keyboard(sources):
    builder = InlineKeyboardBuilder()
    builder.button(text="Все источники", callback_data="save_default_source_0")
    for s in sources:
        builder.button(text=s.name, callback_data=f"save_default_source_{s.id}")
    builder.button(text="Назад", callback_data="settings")
    builder.adjust(1)
    return builder.as_markup()


def get_subscriptions_keyboard(sources: list, user_subs_ids: list):
    builder = InlineKeyboardBuilder()
    for source in sources:
        mark = "🟩" if source.id in user_subs_ids else "⬜️"
        builder.button(text=f"{source.name.lower()} {mark}", callback_data=f"toggle_{source.id}")
    builder.button(text="Назад", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()


def get_help_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()


def get_news_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Обновить", callback_data="last_news"))
    builder.row(types.InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()
