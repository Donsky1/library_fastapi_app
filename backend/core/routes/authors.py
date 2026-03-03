from uuid import UUID

from fastapi import APIRouter
from sqlmodel import select

from backend.core.deps import SessionDep
from backend.core.models import AuthorCreate, AuthorModel, AuthorRead, AuthorUpdate
from backend.core.utils import get_author

router = APIRouter(
    prefix="/authors",
    tags=["authors"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", response_model=list[AuthorRead])
async def read_authors(
    session: SessionDep,
    skip: int = 0,
    limit: int = 100,
) -> list[AuthorRead]:
    st = select(AuthorModel).filter_by(is_deleted=False).offset(skip).limit(limit)
    result = await session.exec(st)
    return result.all()


@router.post("/", response_model=AuthorModel)
async def create_author(
    author_create: AuthorCreate,
    session: SessionDep,
) -> AuthorModel:
    author = AuthorModel.model_validate(author_create)
    session.add(author)
    await session.commit()
    await session.refresh(author)
    return author


@router.get("/{author_id}", response_model=AuthorRead)
async def read_author(
    author_id: UUID,
    session: SessionDep,
) -> AuthorRead:
    author = await get_author(author_id, session)
    return author


@router.delete("/{author_id}")
async def soft_delete_author(
    author_id: UUID,
    session: SessionDep,
) -> None:
    author = await get_author(author_id, session)
    author.is_deleted = True
    await session.commit()


@router.put("/{author_id}", response_model=AuthorRead)
async def update_author(
    author_id: UUID,
    author_in: AuthorCreate,
    session: SessionDep,
) -> AuthorModel:
    author = await get_author(author_id, session)
    upd_dict = author_in.model_dump(exclude_unset=True)
    author.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(author)
    return author


@router.patch("/{author_id}", response_model=AuthorRead)
async def partial_update_author(
    author_id: UUID,
    author_in: AuthorUpdate,
    session: SessionDep,
) -> AuthorModel:
    author = await get_author(author_id, session)
    upd_dict = author_in.model_dump(exclude_unset=True)
    author.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(author)
    return author
