from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict
from src.db.models import Article,Source


"""
Сервис — это класс, где живет вся бизнес-логика приложения. 
Его задача: взять список новостей из парсера, проверить, нет ли их уже в базе (чтобы не дублировать),
 и сохранить новые.

Почему нельзя делать это прямо в парсере? 
Потому что парсер должен уметь только одну вещь — качать данные. 
Если сайт поменяет верстку, мы будем чинить только парсер.
 Если мы поменяем базу с PostgreSQL на MongoDB, мы будем чинить только сервис.
  Это называется Архитектура.
"""

class NewsService:
    def __init__(self,db_session: AsyncSession):
        self.db_session = db_session
    
    async def save_articles(self, articles_data: List[Dict],parser) -> int:
        """
        Сохраняет список новостей в базу и возвращает количество новых добавленных.
        """  
        if not articles_data:
            return 0
        
        new_count = 0

        for data in articles_data:
            # 1. Сначала нам нужно получить объект Source (источника) из базы.
            # Если такого источника (например "Bloomberg") еще нет — создаем его.
            source_name = data["source_name"]
            stmt = select(Source).where(Source.name == source_name)
            result = await self.db_session.execute(stmt)
            source = result.scalar_one_or_none()

            if not source:
                source = Source(name=source_name, base_url=parser.base_url)
                self.db_session.add(source)
                await self.db_session.flush()
            
            # 2. Проверяем, есть ли уже статья с таким URL в базе
            url = data["url"]
            # ✍️ ТУТ НУЖНО НАПИСАТЬ КОД:
            # Сделать select(Article).where(Article.url == url)
            # Выполнить запрос и получить результат (scalar_one_or_none)
            stmt = select(Article).where(Article.url == url)
            result = await self.db_session.execute(stmt)
            existing_article = result.scalar_one_or_none()

            # 3. Если статьи нет — сохраняем!
            if not existing_article:
                article = Article(title = data.get("title", "Без заголовка"),url=data["url"],source_id=source.id)
                self.db_session.add(article)

                await self.db_session.flush()
                from src.tasks.worker import broadcast_article_task
                broadcast_article_task.delay(article.id) 

                new_count += 1
            
        if new_count > 0:
            await self.db_session.commit()
        
        return new_count

