import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from decouple import config as decouple_config # Переименуем, чтобы не было конфликта с alembic.config

from alembic import context

from src.db.base import Base
from src.db.models import User, Source, Article, Subscription

# Это объект конфигурации Alembic (из alembic.ini)
config = context.config

# Настраиваем логирование
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Указываем метаданные. Base.metadata уже содержит информацию обо ВСЕХ моделях,
# которые от него наследуются, поэтому перечислять их по отдельности не нужно.
target_metadata = Base.metadata

# Подтягиваем URL базы данных из нашего .env
config.set_main_option("sqlalchemy.url", decouple_config("DATABASE_URL"))

def run_migrations_offline() -> None:
    """Запуск миграций в 'offline' режиме (без подключения к БД)"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    """Вспомогательная функция для запуска миграций внутри соединения"""
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """Запуск миграций в 'online' режиме (с подключением к БД)"""
    
    # Создаем асинхронный движок
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    # Запускаем асинхронную функцию
    asyncio.run(run_migrations_online())

