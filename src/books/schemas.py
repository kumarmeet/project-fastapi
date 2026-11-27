from datetime import datetime, date
from uuid import UUID

from pydantic import BaseModel


class Book(BaseModel):
    uid: UUID
    title: str
    author: str
    category: str
    price: float
    published_year: date
    is_available: bool
    rating: float
    created_at: datetime
    updated_at: datetime


class BookCreateModel(BaseModel):
    title: str
    author: str
    category: str
    price: float
    published_year: date
    is_available: bool
    rating: float


class BookUpdateModel(BaseModel):
    title: str
    author: str
    category: str
    price: float
    is_available: bool
    rating: float
