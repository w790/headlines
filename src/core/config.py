from decouple import config

BOT_TOKEN = config("TELEGRAM_BOT_TOKEN", default="")
DATABASE_URL = config("DATABASE_URL", default="postgresql+asyncpg://user:password@db:5432/headlines_db")

POSTGRES_USER = config("POSTGRES_USER", default="user")
POSTGRES_PASSWORD = config("POSTGRES_PASSWORD", default="password")
POSTGRES_DB = config("POSTGRES_DB", default="headlines_db")
