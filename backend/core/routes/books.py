import uuid

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from backend.core.deps import SessionDep
from backend.core.models import BookCreate, BookModel, BookRead, BookUpdate
from backend.core.utils import get_author

router = APIRouter(
    prefix="/books",
    tags=["books"],
    responses={404: {"description": "Not found"}},
)


@router.get(
    path="/",
    response_model=list[BookRead],
    description="Read all books",
)
async def read_books(
    session: SessionDep,
    skip: int = 0,
    limit: int = 100,
) -> list[BookRead]:
    st = select(BookModel).where(~BookModel.is_deleted).offset(skip).limit(limit)
    result = await session.exec(st)
    return result.all()


@router.post("/", response_model=BookModel)
async def create_book(
    book_in: BookCreate,
    session: SessionDep,
) -> BookModel:
    await get_author(book_in.author_id, session)
    book = BookModel.model_validate(book_in)
    session.add(book)
    await session.commit()
    await session.refresh(book)
    return book


@router.get("/{book_id}", response_model=BookRead)
async def read_book(
    book_id: uuid.UUID,
    session: SessionDep,
) -> BookRead:
    book = await session.get(BookModel, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.delete("/{book_id}")
async def soft_delete_book(
    book_id: uuid.UUID,
    session: SessionDep,
) -> None:
    book = await session.get(BookModel, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    book.is_deleted = True
    await session.commit()


@router.patch("/{book_id}", response_model=BookRead)
async def partial_update_book(
    book_id: uuid.UUID,
    book_in: BookUpdate,
    session: SessionDep,
) -> BookRead:
    book = await session.get(BookModel, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    await get_author(book_in.author_id, session)

    upd_dict = book_in.model_dump(exclude_unset=True)
    book.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(book)
    return book


@router.put("/{book_id}", response_model=BookRead)
async def update_book(
    book_id: uuid.UUID,
    book_in: BookCreate,
    session: SessionDep,
) -> BookRead:
    book = await session.get(BookModel, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    await get_author(book_in.author_id, session)

    upd_dict = book_in.model_dump(exclude_unset=True)
    book.sqlmodel_update(upd_dict)
    await session.commit()
    await session.refresh(book)
    return book
