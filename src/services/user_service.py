from src.db.models import User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class UserService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def get_or_create_user(self, tg_id: int, username: str = None) -> User:
        result = await self.db_session.execute(select(User).filter_by(tg_id=tg_id))
        user = result.scalar_one_or_none()

        if not user:
            user = User(tg_id=tg_id, username=username)
            self.db_session.add(user)
            await self.db_session.commit()

        return user