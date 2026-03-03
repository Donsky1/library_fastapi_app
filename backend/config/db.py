from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import create_engine

from backend.config.cfg import settings

engine: AsyncEngine = create_async_engine(settings.database_url, echo=True)
engine_sync = create_engine(
    settings.database_sync_url,
    echo=True,
    connect_args={"check_same_thread": False},
)
