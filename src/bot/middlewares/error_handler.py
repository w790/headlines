import logging
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from aiogram.exceptions import TelegramBadRequest

logger = logging.getLogger(__name__)

class IgnoreMessageNotModifiedMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        try:
            return await handler(event, data)
        except TelegramBadRequest as e:
            if "message is not modified" in e.message:
                # Просто логируем для инфо, но не даем боту упасть
                logger.debug("Игнорирую: сообщение не изменено")
                return None
            raise e # Все остальные ошибки (типа Message to delete not found) прокидываем
