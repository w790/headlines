from abc import ABC, abstractmethod
from typing import List,Dict,Optional
import httpx
import asyncio

class BaseParser(ABC):
    def __init__(self,base_url: str):
        self.base_url = base_url
        # Браузеры всегда шлют User-Agent, чтобы сайты знали, кто пришел.
        # Мы притворимся обычным Chrome, чтобы нас не заблокировали сразу.
        self.headers = {
            "User-Agent" : "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        }

    def normalize_url(self, url: str) -> str:

        if not url:
            return ""

        if "?" in url:
            url = url.split("?")[0]

        if "#" in url:
            url = url.split("#")[0]
        return url.strip()

    async def _fetch_data(self, url:str) -> Optional[str]:
        """Универсальный помощник: скачивает HTML любой страницы."""
        async with httpx.AsyncClient(headers=self.headers, follow_redirects=True) as client:
            try:
                response = await client.get(url, timeout=10.0)
                response.raise_for_status()  # Выкинет ошибку, если сайт ответит '404' или '500'
                return response.text
            except Exception as e:
                print(f"❌ Ошибка при запросе {url}: {e}")
                return None
    @abstractmethod
    async def parse(self) -> List[Dict[str, str]]:
        """
               Метод-заглушка. Любой 'наследник' (например BloombergParser)
               ОБЯЗАН будет реализовать свою логику здесь.
        """
        pass