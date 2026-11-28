from datetime import datetime
from typing import List
from uuid import UUID

from pydantic import BaseModel, Field, EmailStr

from books.schemas import Book, BookDetailModel
from reviews.schemas import Review


class User(BaseModel):
    uid: UUID
    username: str
    email: str
    first_name: str
    last_name: str
    is_verified: bool
    role: str
    created_at: datetime
    updated_at: datetime


class UserBookModel(User):
    books: List[BookDetailModel]


class UserCreateModel(BaseModel):
    username: str | None = Field(default=None, max_length=20)
    email: EmailStr = Field(max_length=50)
    first_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    email: str
    password: str
