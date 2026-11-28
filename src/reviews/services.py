from uuid import UUID

from fastapi import HTTPException, status
from sqlmodel import select, desc
from sqlmodel.ext.asyncio.session import AsyncSession

from db.models import Reviews
from auth.services import UserService
from books.services import BookService
from reviews.schemas import ReviewCreateModel


book_service = BookService()
user_service = UserService()


class ReviewService:
    async def add_review(self, user_uid: UUID, book_uid: UUID, review_data: ReviewCreateModel, session: AsyncSession):
        try:
            book = await book_service.get_book(book_uid, session)

            if not book:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

            review_dict = review_data.model_dump()
            new_review = Reviews(**review_dict)
            new_review.user_uid = user_uid
            new_review.book_uid = book_uid

            session.add(new_review)
            await session.flush()  # Changed from commit() to flush()
            await session.refresh(new_review)

            return new_review
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": str(e)}
            )
