from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel.ext.asyncio.session import AsyncSession

from backend.config.cfg import settings
from backend.config.db import engine


async def get_session() -> Generator[AsyncSession, None, None]:
    async with AsyncSession(engine) as session:
        yield session


oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/users/login")
SessionDep = Annotated[AsyncSession, Depends(get_session)]
OAuth2Dep = Annotated[str, Depends(oauth2_scheme)]
OAuth2DepForm = Annotated[OAuth2PasswordRequestForm, Depends()]
