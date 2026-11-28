from datetime import datetime, timezone
from typing import Optional, List
from uuid import UUID, uuid7

from pydantic import EmailStr
from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg

from books import models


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

    books: List["models.Book"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )


    @staticmethod
    def extract_user_name(email: str):
        return email.split("@")[0]

    def __repr__(self) -> str:
        return f"<User {self.username}>"
