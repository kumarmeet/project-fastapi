from uuid import UUID

from fastapi import APIRouter, status, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from auth.dependencies import AccessTokenBearer, RoleChecker
from db.main import get_session
from reviews.schemas import Review, ReviewCreateModel
from reviews.services import ReviewService

review_router = APIRouter()

review_service = ReviewService()
access_token_bearer = AccessTokenBearer()
role_checker = RoleChecker(["admin", "user"])
admin_role = RoleChecker(["admin"])


@review_router.post(
    "/book/{book_uid}",
    response_model=Review,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(role_checker)]
)
async def create_book(
    book_uid: UUID,
    review: ReviewCreateModel,
    session: AsyncSession = Depends(get_session),
    user_details: dict = Depends(AccessTokenBearer()),
):
    user_uid = user_details.get("user")["uid"]
    new_review = await review_service.add_review(user_uid, book_uid, review, session)
    return new_review
