from fastapi import FastAPI

from backend.config.cfg import settings
from backend.core.routes import authors, books, users

app = FastAPI(title=settings.project_name, openapi_prefix=settings.API_V1_STR)

app.include_router(books.router)
app.include_router(authors.router)
app.include_router(users.router)
