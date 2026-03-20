import httpx
from abc import ABC, abstractmethod
from typing import List, Dict

class BaseParser(ABC):
    def __init__(self):
        # User-Agent нужен, чтобы сайты не блокировали нас как бота
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
        }

    @abstractmethod
    async def parse(self) -> List[Dict[str, str]]:
        """Метод должен вернуть список словарей типа {'title': 'Заголовок', 'url': 'ссылка'}"""
        pass

    async def _get_html(self, url: str) -> str:
        """Вспомогательный асинхронный метод для загрузки страницы"""
        async with httpx.AsyncClient(headers=self.headers, follow_redirects=True) as client:
            response = await client.get(url, timeout=10.0)
            response.raise_for_status()
            return response.text