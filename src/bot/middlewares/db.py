from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import async_sessionmaker
from src.db.models import User
from sqlalchemy import select

class DbSessionMiddleware(BaseMiddleware):
    def __init__(self, session_pool: async_sessionmaker):
        super().__init__()
        self.session_pool = session_pool

    async def __call__(self, handler, event, data) -> Any:
        async with self.session_pool() as session:
            data["db_session"] = session

            user_tg = data.get("event_from_user")
            user = None                             

            if user_tg:
                result = await session.execute(
                    select(User).where(User.tg_id == user_tg.id)
                )
                user = result.scalar_one_or_none()

                if not user:
                    user = User(tg_id=user_tg.id, username=user_tg.username)
                    session.add(user)
                    await session.commit()

                    await session.refresh(user)

            data["user"] = user

            return await handler(event, data)
