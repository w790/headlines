from bs4 import BeautifulSoup
from .base import BaseParser
from src.core.logger import get_logger

logger = get_logger(__name__)

class CnbcParser(BaseParser):
    def __init__(self):
        super().__init__()
        self.url = "https://www.cnbc.com/world-news/"
        self.domain = "cnbc.com"

    async def parse(self):
        html = await self._get_html(self.url)

        if not html:
            logger.error(f"❌ [{self.domain}] Не удалось получить HTML код страницы")
            return []

        soup = BeautifulSoup(html, 'html.parser')
        articles = []

        cards = soup.find_all('div', class_='Card-title', limit=10)

        if not cards:
            cards = soup.find_all('a', class_='Card-title', limit=10)

        logger.warning(f"🔍 [{self.domain}] Найдено потенциальных заголовков: {len(cards)}")

        for card in cards:

            link_tag = card if card.name == 'a' else card.find('a')

            if not link_tag:
                continue

            title = link_tag.get_text(strip=True)
            href = link_tag.get('href')

            if href and title:
                if not href.startswith('http'):
                    href = f"https://www.cnbc.com{href}"

                articles.append({
                    "title": title,
                    "url": self.normalize_url(href),
                    "source_name": "CNBC"
                })

        return articles
