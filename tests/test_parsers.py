import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.parser.kommersant import KommersantParser
from src.parser.cnbc import CnbcParser
from src.parser.bloomberg import BloombergParser

@pytest.mark.asyncio
async def test_kommersant_parser_success():
    html = """
    <html>
        <body>
            <a class="uho__link" href="/doc/123">Тестовая новость Коммерсант</a>
        </body>
    </html>
    """
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.text = html
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.get", return_value=mock_response):
        parser = KommersantParser()
        articles = await parser.parse()

    assert len(articles) == 1
    assert articles[0]["title"] == "Тестовая новость Коммерсант"
    assert "kommersant.ru/doc/123" in articles[0]["url"]

@pytest.mark.asyncio
async def test_cnbc_parser_success():
    html = """
    <html>
        <body>
            <a class="Card-title" href="/2024/01/01/test.html">CNBC Title</a>
        </body>
    </html>
    """
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.text = html
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.get", return_value=mock_response):
        parser = CnbcParser()
        articles = await parser.parse()

    assert len(articles) == 1
    assert articles[0]["title"] == "CNBC Title"
    assert "cnbc.com" in articles[0]["url"]

@pytest.mark.asyncio
async def test_bloomberg_parser_success():
    rss_xml = """
    <rss version="2.0">
        <channel>
            <item>
                <title>Bloomberg Business</title>
                <link>https://www.bloomberg.com/news/articles/2024?utm_source=rss</link>
            </item>
        </channel>
    </rss>
    """
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.text = rss_xml
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.get", return_value=mock_response):
        parser = BloombergParser()
        articles = await parser.parse()

    assert len(articles) == 1
    assert articles[0]["title"] == "Bloomberg Business"

    assert "?" not in articles[0]["url"]
    assert "bloomberg.com/news/articles/2024" in articles[0]["url"]

def test_url_normalization():
    parser = KommersantParser()
    url = "https://example.com/article?utm_source=fb&utm_medium=social#section1"
    clean_url = parser.normalize_url(url)
    assert clean_url == "https://example.com/article"

@pytest.mark.asyncio
async def test_parser_empty_html():
    html = "<html><body><div>No news here</div></body></html>"
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.text = html
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.get", return_value=mock_response):
        parser = KommersantParser()
        articles = await parser.parse()

    assert len(articles) == 0
