from datetime import timedelta

from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from auth.schemas import UserCreateModel, User, UserLogin

from sqlmodel.ext.asyncio.session import AsyncSession

from auth.services import UserService
from auth.utils import create_access_token, verify_password, get_token
from config import Config

from db.main import get_session


auth_router = APIRouter()
user_service = UserService()


@auth_router.post("/signup", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user_account(user_data: UserCreateModel, session: AsyncSession = Depends(get_session)):
    email = user_data.email

    is_user_exists = await user_service.get_user_exists(email, session)

    if is_user_exists:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User already exists")

    new_user = await user_service.create_user(user_data, session)

    return get_token(email, new_user)


@auth_router.post("/login", response_model=User, status_code=status.HTTP_200_OK)
async def login_user(login_data: UserLogin, session: AsyncSession = Depends(get_session)):
    email = login_data.email
    password = login_data.password

    is_user_exists = await user_service.get_user_by_email(email, session)

    if is_user_exists is not None:
        password_valid = verify_password(password, is_user_exists.password)

        if password_valid:
            return get_token(email, is_user_exists, True)

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
