from datetime import datetime, date
from typing import Optional
from uuid import UUID, uuid7

import sqlalchemy.dialects.postgresql as pg
from sqlmodel import SQLModel, Field, Column, Relationship

from auth import models


class Book(SQLModel, table=True):
    __tablename__ = 'books'
    uid: UUID = Field(sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid7))
    user_uid: Optional[UUID] = Field(default=None, foreign_key="users.uid", ondelete="CASCADE")
    title: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    author: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    category: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    price: float = Field(sa_column=Column(pg.FLOAT, nullable=True, default=0.0))
    published_year: date = Field(sa_column=Column(pg.DATE, nullable=True, default=0))
    is_available: bool = Field(sa_column=Column(pg.BOOLEAN, nullable=True, default=False))
    rating: float = Field(sa_column=Column(pg.FLOAT, nullable=True, default=0.0))
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, nullable=False, default=datetime.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, nullable=False, default=datetime.now()))

    user: Optional["models.User"] = Relationship(back_populates="books")

    def __repr__(self) -> str:
        return f"<Book {self.uid}>"
