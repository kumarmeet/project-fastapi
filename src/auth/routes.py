from datetime import datetime

from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.responses import JSONResponse

from auth.dependencies import RefreshTokenBearer, AccessTokenBearer, get_current_users, RoleChecker
from auth.schemas import UserCreateModel, User, UserLogin, UserBookModel

from sqlmodel.ext.asyncio.session import AsyncSession

from auth.services import UserService
from auth.utils import create_access_token, verify_password, get_token

from db.main import get_session
from db.redis import add_jti_to_block


auth_router = APIRouter()
user_service = UserService()
role_checker = RoleChecker(["admin", "user"])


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


@auth_router.post("/refresh-token", status_code=status.HTTP_200_OK)
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(data=token_details["user"])
        return JSONResponse(content={"access_token": new_access_token}, status_code=status.HTTP_200_OK)

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid or expired token")


@auth_router.get("/me", status_code=status.HTTP_200_OK, response_model=UserBookModel)
async def get_user(user: dict = Depends(get_current_users), _: bool = Depends(role_checker)):
    return user


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):
    jti = token_details["jti"]

    await add_jti_to_block(jti)
    return JSONResponse(
        content={"message": "logged out successfully"},
        status_code=status.HTTP_200_OK
    )
