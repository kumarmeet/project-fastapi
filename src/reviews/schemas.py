from datetime import datetime, date
from uuid import UUID

from pydantic import BaseModel


class Review(BaseModel):
    uid: UUID
    user_uid: UUID
    book_uid: UUID
    rating: int
    review_text: str
    created_at: datetime
    updated_at: datetime


class ReviewCreateModel(BaseModel):
    rating: int
    review_text: str
