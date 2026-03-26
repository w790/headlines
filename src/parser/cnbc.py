import xml.etree.ElementTree as ET
from src.parser.base import BaseParser
from typing import List, Dict


class CNBCParser(BaseParser):
    def __init__(self):
        # Инициализируем базовый класс, основной домен для логов/нормализации
        super().__init__(base_url="https://www.cnbc.com")

        # Список тематических фидов для инвесторов
        self.rss_feeds = {
            "TopNews": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
            "Business": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10001147",
            "Earnings": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839135",
            "Economy": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258",
            "Finance": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664",
            "Investing": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839069"
        }

    async def parse(self) -> List[Dict]:
        articles = []
        seen_urls = set()  # Чтобы не дублировать новости, если они попали в две ленты

        for category, url in self.rss_feeds.items():
            # 1. Скачиваем XML данные (используем твой новый метод _fetch_data)
            xml_text = await self._fetch_data(url)
            if not xml_text:
                continue

            try:
                # 2. Парсим XML структуру
                root = ET.fromstring(xml_text)

                # Ищем все <item> в текущей ленте
                # Берем, например, последние 7 новостей из каждой рубрики
                for item in root.findall(".//item")[:7]:
                    title_el = item.find("title")
                    link_el = item.find("link")
                    desc_el = item.find("description")  # Добавили
                    date_el = item.find("pubDate")  # Добавили

                    if title_el is not None and link_el is not None:
                        title = title_el.text.strip()
                        url_link = link_el.text.strip()

                        # Проверка на дубликаты (одна новость может быть и в Business, и в Markets)
                        if url_link not in seen_urls:
                            articles.append({
                                "title": title_el.text.strip(),
                                "description": desc_el.text.strip() if desc_el is not None else "",
                                "published_at": date_el.text.strip() if date_el is not None else None,
                                "url": self.normalize_url(url_link),
                                "source_name": f"CNBC ({category})"
                            })
                            seen_urls.add(url_link)

            except ET.ParseError as e:
                print(f"⚠️ Ошибка парсинга XML для CNBC {category}: {e}")
                continue

        return articles
