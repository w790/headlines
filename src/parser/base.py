import httpx
from abc import ABC, abstractmethod
from typing import List, Dict
from src.core.logger import get_logger

logger = get_logger(__name__)

class BaseParser(ABC):
    def __init__(self):

        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0"
        }

    def normalize_url(self, url: str) -> str:

        if not url:
            return ""

        if "?" in url:
            url = url.split("?")[0]

        if "#" in url:
            url = url.split("#")[0]
        return url.strip()

    @abstractmethod
    async def parse(self) -> List[Dict[str, str]]:

        pass

    async def _get_html(self, url: str) -> str:

        headers = self.headers.copy()

        domain_parts = url.split('/')
        if len(domain_parts) >= 3:
            headers["Referer"] = f"{domain_parts[0]}//{domain_parts[2]}/"

        async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
            response = await client.get(url, timeout=10.0)
            response.raise_for_status()
            return response.text
