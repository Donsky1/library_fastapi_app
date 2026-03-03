import uuid
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select

from backend.config.cfg import settings
from backend.core.deps import OAuth2DepForm, SessionDep
from backend.core.models import Token, UserCreate, UserModel, UserPartialUpdate, UserRead, UserUpdate
from backend.core.utils import (
    create_access_token,
    get_authenticated_user,
    get_current_active_superuser,
    get_current_active_user,
    get_password_hash,
)

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}},
)

ActiveUserDep = Annotated[UserModel, Depends(get_current_active_superuser)]


@router.post("/login")
async def login_for_access_token(form_data: OAuth2DepForm, session: SessionDep) -> Token:
    user = await get_authenticated_user(form_data.username, form_data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)

    return Token(access_token=access_token, token_type="bearer")


@router.get("/")
async def read_users(
    active_superuser: ActiveUserDep,
    session: SessionDep,
    skip: int = 0,
    limit: int = 100,
) -> list[UserRead]:
    stmt = select(UserModel).offset(skip).limit(limit)
    result = await session.exec(stmt)
    return result.all()


@router.get("/{user_id}", response_model=UserRead)
async def read_user(user_id: uuid.UUID, active_superuser: ActiveUserDep, session: SessionDep) -> UserModel:
    return await session.get(UserModel, user_id)


@router.post("/", response_model=UserRead)
async def create_user(
    active_superuser: ActiveUserDep,
    user_in: UserCreate,
    session: SessionDep,
) -> UserModel:
    stmt = select(UserModel).where(UserModel.username == user_in.username)
    result = await session.exec(stmt)

    if result.all():
        raise HTTPException(status_code=400, detail="User already exists")

    create_data = user_in.model_dump(exclude_unset=True)
    password = create_data.pop("password")
    create_data.update(
        {
            "hashed_password": get_password_hash(password),
            "is_staff": False,
        }
    )
    user = UserModel.model_validate(create_data)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@router.patch("/{user_id}", response_model=UserRead)
async def partial_update_user(
    user_id: uuid.UUID,
    user_in: UserPartialUpdate,
    session: SessionDep,
    active_superuser: ActiveUserDep,
) -> UserRead:
    user = await session.get(UserModel, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    upd_dict = user_in.model_dump(exclude_unset=True)
    user.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(user)
    return user


@router.put("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: uuid.UUID,
    user_in: UserUpdate,
    session: SessionDep,
    active_superuser: ActiveUserDep,
) -> UserRead:
    user = await session.get(UserModel, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    upd_dict = user_in.model_dump(exclude_unset=True)
    user.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(user)
    return user


@router.delete("/{user_id}", response_model=UserRead)
async def deactivate_user(user_id: uuid.UUID, session: SessionDep, active_superuser: ActiveUserDep) -> UserRead:
    user = await session.get(UserModel, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False
    await session.commit()
    return user


@router.get("/me/", response_model=UserRead)
async def read_users_me(current_user: Annotated[UserModel, Depends(get_current_active_user)]) -> UserRead:
    return current_user
