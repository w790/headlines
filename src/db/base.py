from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from decouple import config
from sqlalchemy.pool import NullPool

# Engine — это "пульт управления" подключением к базе. 
# echo=True заставит SQLAlchemy выводить в консоль все SQL-запросы (очень полезно для обучения!).
# poolclass=NullPool отключает внутренний пул соединений — это полезно для воркеров Celery, 
# чтобы каждое соединение было чистым и не возникало конфликтов между процессами.
engine = create_async_engine(
    config("DATABASE_URL"), 
    echo=True, 
    poolclass=NullPool
)

# async_sessionmaker — это "фабрика" для создания сессий.
# expire_on_commit=False гарантирует, что объекты не "протухнут" после того, как мы сохраним их в базу.
# Это критично для асинхронного кода.
async_session = async_sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# Base — это "отец" всех наших будущих моделей. 
# Наследуясь от него, классы (таблицы) автоматически регистрируются в SQLAlchemy.
class Base(DeclarativeBase):
    pass


