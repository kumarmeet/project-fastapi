from typing import List
from uuid import UUID

from fastapi import APIRouter, status, HTTPException, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from auth.dependencies import AccessTokenBearer, RoleChecker
from books.schemas import BookCreateModel, BookUpdateModel, Book, BookDetailModel
from books.services import BookService
from db.main import get_session

book_router = APIRouter()
book_service = BookService()
access_token_bearer = AccessTokenBearer()
role_checker = RoleChecker(["admin", "user"])
admin_role = RoleChecker(["admin"])


@book_router.get(
    "/",
    response_model=List[Book],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(role_checker)]
)
async def get_all_books(
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(AccessTokenBearer),
):
    books = await book_service.get_all_books(session)
    return books


@book_router.get(
    "/users",
    response_model=List[Book],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(role_checker)]
)
async def get_all_books(
    session: AsyncSession = Depends(get_session),
    user_details: dict = Depends(AccessTokenBearer()),
):
    user_uid = user_details.get("user")["uid"]
    books = await book_service.get_user_books(user_uid, session)
    return books


@book_router.post(
    "/",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(role_checker)]
)
async def create_book(
    book: BookCreateModel,
    session: AsyncSession = Depends(get_session),
    user_details: dict = Depends(AccessTokenBearer()),
):
    user_uid = user_details.get("user")["uid"]


    new_book = await book_service.create_book(user_uid, book, session)
    return new_book


@book_router.get(
    "/{book_uid}", response_model=BookDetailModel,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(role_checker)]
)
async def get_book(
    book_uid: UUID, session: AsyncSession = Depends(get_session),
    _: dict = Depends(AccessTokenBearer()),
):
    book = await book_service.get_book(book_uid, session)

    if book:
        return book

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")


@book_router.patch(
    "/{book_uid}", response_model=Book,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(role_checker)]
)
async def update_book(
    book_uid: UUID,
    book_data: BookUpdateModel,
    session: AsyncSession = Depends(get_session),
    _: dict = Depends(AccessTokenBearer()),
):
    updated_book = await book_service.update_book(book_uid, book_data, session)

    if updated_book:
        return updated_book

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")


@book_router.delete(
    "/{book_uid}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(role_checker)]
)
async def delete_book(
    book_uid: UUID, session: AsyncSession = Depends(get_session),
    _: dict = Depends(AccessTokenBearer()),
):
    book = await book_service.delete_book(book_uid, session)

    if book:
        return book

    raise HTTPException(status_code=status.HTTP_204_NO_CONTENT, detail=f"Book not found with id: {book_uid}")


# @app.get("/get-headers", status_code=http.HTTPStatus.OK)
# async def get_headers(
#     accept: str = Header(None),
#     content_type: str = Header(None),
#     user_agent: str = Header(None),
#     host: str = Header(None),
# ):
#     request_headers = {
#         "accept": accept,
#         "Content-Type": content_type,
#         "User-Agent": user_agent,
#         "Host": host
#     }
#
#     return {"headers": request_headers}
