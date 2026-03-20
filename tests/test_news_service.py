import pytest
from unittest.mock import AsyncMock, MagicMock
from src.services.news_service import NewsService
from src.db.models import Article, Source

@pytest.mark.asyncio
async def test_update_source_url_deduplication():

    session = AsyncMock()

    mock_source = Source(id=1, name="test.ru")
    res_source = MagicMock()
    res_source.scalar_one_or_none.return_value = mock_source

    session.add = MagicMock()

    res_urls = MagicMock()
    res_urls.scalars.return_value.all.return_value = ["https://test.ru/duplicate"]

    res_titles = MagicMock()
    res_titles.scalars.return_value.all.return_value = []

    session.execute.side_effect = [res_source, res_urls, res_titles]

    parser = MagicMock()
    parser.domain = "test.ru"
    parser.parse = AsyncMock(return_value=[
        {"title": "Новая статья", "url": "https://test.ru/new"},
        {"title": "Дубликат статьи", "url": "https://test.ru/duplicate"}
    ])

    service = NewsService(session)
    await service.update_source(parser)

    assert session.add.call_count == 1
    added_article = session.add.call_args[0][0]
    assert added_article.url == "https://test.ru/new"

@pytest.mark.asyncio
async def test_update_source_similarity_deduplication():
    session = AsyncMock()

    mock_source = Source(id=1, name="test.ru")
    res_source = MagicMock()
    res_source.scalar_one_or_none.return_value = mock_source

    session.add = MagicMock()

    res_urls = MagicMock()
    res_urls.scalars.return_value.all.return_value = []

    res_titles = MagicMock()
    res_titles.scalars.return_value.all.return_value = ["Цены на нефть снова выросли сегодня"]

    session.execute.side_effect = [res_source, res_urls, res_titles]

    parser = MagicMock()
    parser.domain = "test.ru"
    parser.parse = AsyncMock(return_value=[
        {"title": "Цены на нефть снова выросли сегодня.", "url": "https://test.ru/similar"}
    ])

    service = NewsService(session)
    await service.update_source(parser)

    assert session.add.call_count == 0
