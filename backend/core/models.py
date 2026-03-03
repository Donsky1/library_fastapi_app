from datetime import date, datetime
from uuid import UUID, uuid4

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel


class Token(SQLModel):
    access_token: str
    token_type: str


class TokenData(SQLModel):
    username: str | None = None


class HistoryModel(SQLModel):
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class SoftDeleteMixin(SQLModel):
    is_deleted: bool = Field(default=False, nullable=False)


class UserBase(SQLModel):
    username: EmailStr
    first_name: str | None
    last_name: str | None


class UserCreate(UserBase):
    username: EmailStr
    password: str = Field(min_length=6, max_length=255)
    first_name: str | None
    last_name: str | None


class UserRead(UserBase):
    id: UUID
    is_staff: bool | None
    is_superuser: bool
    is_active: bool


class UserUpdate(SQLModel):
    username: EmailStr
    first_name: str
    last_name: str


class UserPartialUpdate(SQLModel):
    username: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None


class UserModel(HistoryModel, table=True):
    __tablename__ = "user"

    username: EmailStr = Field(max_length=255, nullable=False, unique=True)
    hashed_password: str = Field(nullable=False)
    first_name: str | None = Field(default=None, nullable=True)
    last_name: str | None = Field(default=None, nullable=True)
    is_superuser: bool = Field(default=False, nullable=True)
    is_staff: bool | None = Field(default=None, nullable=True)
    is_active: bool | None = Field(default=True, nullable=True)


class AuthorCreate(SQLModel):
    first_name: str = Field(max_length=255)
    last_name: str = Field(max_length=255)
    date_of_birth: date = Field(nullable=True)


class AuthorUpdate(SQLModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None


class AuthorRead(AuthorCreate):
    id: UUID


class AuthorModel(AuthorCreate, SoftDeleteMixin, HistoryModel, table=True):
    __tablename__ = "author"

    books: list["BookModel"] = Relationship(back_populates="author")


class BookCreate(SQLModel):
    title: str = Field(max_length=255)
    publication_year: int = Field(nullable=True)
    description: str = Field(nullable=True)

    author_id: UUID = Field(foreign_key="author.id")


class BookUpdate(SQLModel):
    title: str | None = None
    publication_year: int | None = None
    description: str | None = None
    author_id: UUID | None = None


class BookRead(BookCreate):
    id: UUID
    created_at: datetime


class BookModel(BookCreate, SoftDeleteMixin, HistoryModel, table=True):
    __tablename__ = "book"

    author: AuthorModel = Relationship(back_populates="books")
