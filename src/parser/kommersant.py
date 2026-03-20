from bs4 import BeautifulSoup
from .base import BaseParser
from src.core.logger import get_logger

logger = get_logger(__name__)

class KommersantParser(BaseParser):
    def __init__(self):
        super().__init__()
        self.url = "https://www.kommersant.ru/archive/news"
        self.domain = "kommersant.ru"

    async def parse(self):
        html = await self._get_html(self.url)
        soup = BeautifulSoup(html, 'html.parser')
        articles = []

        links = soup.find_all('a', class_='uho__link', limit=10)

        for link in links:
            title = link.get_text(strip=True)
            href = link.get('href')

            if href and not href.startswith('http'):
                href = f"https://www.kommersant.ru{href}"

            if title and href:
                articles.append({
                    "title": title,
                    "url": self.normalize_url(href),
                    "source_name": "Коммерсантъ"
                })
        return articles
