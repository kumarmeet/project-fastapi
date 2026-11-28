from datetime import datetime, date
from typing import Optional, List
from uuid import UUID, uuid7

from pydantic import EmailStr
from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg


class User(SQLModel, table=True):
    __tablename__ = "users"

    uid: UUID = Field(sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid7))
    username: str = Field(sa_column=Column(pg.TEXT, nullable=False, default="", unique=True))
    email: EmailStr = Field(sa_column=Column(pg.TEXT, nullable=False, default="", unique=True))
    first_name: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    last_name: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    is_verified: bool = Field(sa_column=Column(pg.BOOLEAN, nullable=False, default=False))
    password: str = Field(exclude=True, sa_column=Column(pg.TEXT, nullable=False, default=""))
    role: str = Field(sa_column=Column(pg.VARCHAR, nullable=False, server_default="user"))
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP, nullable=False, default=datetime.now,
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP, nullable=False,
            default=datetime.now,
            onupdate=datetime.now
        )
    )

    books: List[Book] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )

    reviews: List[Reviews] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )

    @staticmethod
    def extract_user_name(email: str):
        return email.split("@")[0]

    def __repr__(self) -> str:
        return f"<User {self.username}>"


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

    user: Optional[User] = Relationship(back_populates="books")
    reviews: List[Reviews] = Relationship(
        back_populates="book", sa_relationship_kwargs={"lazy": "selectin"}
    )

    def __repr__(self) -> str:
        return f"<Book {self.uid}>"


class Reviews(SQLModel, table=True):
    __tablename__ = 'reviews'
    uid: UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid7
        )
    )
    rating: int = Field(lt=5, sa_column=Column(pg.FLOAT, nullable=True, default=0.0))
    review_text: str = Field(sa_column=Column(pg.TEXT, nullable=True, default=""))
    user_uid: Optional[UUID] = Field(default=None, foreign_key="users.uid", ondelete="CASCADE")
    book_uid: Optional[UUID] = Field(default=None, foreign_key="books.uid", ondelete="CASCADE")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, nullable=False, default=datetime.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, nullable=False, default=datetime.now()))

    user: Optional[User] = Relationship(back_populates="reviews")
    book: Optional[Book] = Relationship(back_populates="reviews")

    def __repr__(self) -> str:
        return f"<Reviews {self.book_uid} by user {self.user_uid}>"
