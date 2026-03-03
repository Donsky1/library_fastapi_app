import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, status
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from backend.config.cfg import settings
from backend.core.deps import OAuth2Dep, SessionDep
from backend.core.models import AuthorModel, TokenData, UserModel

PASSWORD_HASH = PasswordHash.recommended()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return PASSWORD_HASH.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return PASSWORD_HASH.hash(password)


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expires_delta = expires_delta or timedelta(minutes=15)
    expire = datetime.now(UTC) + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


async def get_author(author_id: uuid.UUID, session: AsyncSession) -> AuthorModel:
    author = await session.get(AuthorModel, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


async def get_user_from_db(username: str, session: AsyncSession) -> UserModel | None:
    st = select(UserModel).where(UserModel.username == username)
    instance = await session.exec(st)
    return instance.first()


async def get_authenticated_user(username: str, password: str, session: AsyncSession) -> UserModel | None:
    user = await get_user_from_db(username, session)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def get_current_user(token: OAuth2Dep, session: SessionDep) -> UserModel:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception

    user = await get_user_from_db(username=token_data.username, session=session)
    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(current_user: Annotated[UserModel, Depends(get_current_user)]):
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user


async def get_current_active_superuser(current_user: Annotated[UserModel, Depends(get_current_user)]):
    if not current_user.is_superuser or not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The user doesn't have enough privileges")
    return current_user
