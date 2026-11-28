from uuid import UUID

from sqlmodel import select, desc
from sqlmodel.ext.asyncio.session import AsyncSession

from auth.models import User
from books.models import Book
from books.schemas import BookCreateModel, BookUpdateModel


class BookService:

    async def get_all_books(self, session: AsyncSession):
        statement = select(Book).order_by(desc(Book.created_at))
        result = await session.exec(statement)
        return result.all()


    async def get_user_books(self, user_id: UUID, session: AsyncSession):
        statement = (
            select(Book)
            .where(Book.user_uid == user_id)
            .order_by(desc(Book.created_at))
        )

        result = await session.exec(statement)
        return result.all()

    async def get_book(self, book_uid: UUID, session: AsyncSession):
        statement = select(Book).where(Book.uid == book_uid)
        result = await session.exec(statement)
        return result.first()

    async def create_book(self, user_uid: UUID, book_data: BookCreateModel, session: AsyncSession):
        book_dict = book_data.model_dump()
        new_book = Book(**book_dict)
        new_book.user_uid = user_uid

        session.add(new_book)
        await session.flush()  # Changed from commit() to flush()
        await session.refresh(new_book)

        return new_book

    async def update_book(
        self,
        book_uid: UUID,
        update_data: BookUpdateModel,
        session: AsyncSession,
    ):
        book_to_update = await self.get_book(book_uid, session)

        if book_to_update is None:
            return None

        update_book = update_data.model_dump(exclude_unset=True)

        for key, value in update_book.items():
            setattr(book_to_update, key, value)

        await session.flush()  # Changed from commit() to flush()
        await session.refresh(book_to_update)

        return book_to_update

    async def delete_book(self, book_uid: UUID, session: AsyncSession):
        book_to_delete = await self.get_book(book_uid, session)

        if book_to_delete is None:
            return None

        await session.delete(book_to_delete)
        await session.flush()  # Changed from commit() to flush()

        return True
