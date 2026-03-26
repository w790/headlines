import xml.etree.ElementTree as ET
from src.parser.base import BaseParser
from typing import List,Dict

class BloombergParser(BaseParser):
    def __init__(self):
        super().__init__(base_url="https://feeds.bloomberg.com/markets/news.rss")

    async def parse(self) -> List[Dict]:
        # 1. Скачиваем XML
        xml_text = await self._fetch_data(self.base_url)
        if not xml_text:
            return []
        # 2. Превращаем текст в XML-дерево
        root = ET.fromstring(xml_text)
        # 3. Ищем все теги <item> - это и есть отдельные новости
        articles = []
        for item in root.findall(".//item"):
            title = item.find("title")
            link = item.find("link")
            
            if title is not None and link is not None:
                articles.append({
                    "title": title.text,
                    "description": "",
                    "published_at": None,
                    "url": self.normalize_url(link.text),
                    "source_name": "Bloomberg"
                })
        return articles
