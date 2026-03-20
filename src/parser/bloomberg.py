import xml.etree.ElementTree as ET
from .base import BaseParser
from src.core.logger import get_logger

logger = get_logger(__name__)

class BloombergParser(BaseParser):
\
\
\
\
\
\

    def __init__(self):
        super().__init__()
        self.url = "https://feeds.bloomberg.com/markets/news.rss"
        self.domain = "bloomberg.com"

        self.rss_headers = {
            "User-Agent": "Mozilla/5.0 (compatible; RSSReader/1.0)",
            "Accept": "application/rss+xml, application/xml, text/xml; q=0.9, */*; q=0.8",
        }

    async def parse(self):
        try:
            html = await self._get_rss(self.url)
        except Exception as e:
            logger.error(f"⚠️ Bloomberg: не удалось получить RSS: {e}")
            return []

        articles = []
        try:
            root = ET.fromstring(html)
        except ET.ParseError as e:
            logger.error(f"⚠️ Bloomberg: ошибка парсинга XML: {e}")
            return []

        items = root.findall(".//item")

        for item in items[:10]:
            title_el = item.find("title")
            link_el  = item.find("link")

            if title_el is None or link_el is None:
                continue

            title = (title_el.text or "").strip()
            url   = (link_el.text or "").strip()

            if not title or not url:
                continue

            articles.append({
                "title": title,
                "url": self.normalize_url(url),
                "source_name": "Bloomberg",
            })

        return articles

    async def _get_rss(self, url: str) -> str:

        import httpx
        async with httpx.AsyncClient(
            headers=self.rss_headers, follow_redirects=True, timeout=15.0
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text
