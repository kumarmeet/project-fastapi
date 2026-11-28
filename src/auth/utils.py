import logging
from datetime import timedelta, datetime, UTC
import uuid

import jwt
from jwt import PyJWTError
from passlib.context import CryptContext

from fastapi import status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from config import Config

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None, refresh: bool = False) -> str:
    # to_encode = data.copy()
    to_encode = {"user": data, "exp": datetime.now() + (
        expires_delta if expires_delta is not None else timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
    ), "jti": str(uuid.uuid7()), "refresh": refresh}

    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=int(Config.ACCESS_TOKEN_EXPIRE_MINUTES))

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, key=Config.SECRET_KEY, algorithm=Config.ALGORITHM)

    return encoded_jwt


def decode_token(token: str) -> dict | None:
    try:
        token_data = jwt.decode(token, key=Config.SECRET_KEY, algorithms=Config.ALGORITHM)
        return token_data
    except PyJWTError as err:
        logging.exception(err)
        return None


def get_token(email: str, user: dict, is_login_path: bool = False):
    access_token, refresh_token = (
        create_access_token(
            data={
                "email": email,
                "uid": str(user.uid),
                "role": str(user.role)
            }
        ),

        create_access_token(
            data={
                "email": email,
                "uid": str(user.uid),
                "role": str(user.role)
            },
            expires_delta=timedelta(days=int(Config.REFRESH_EXPIRY_DAYS)),
            refresh=True
        )
    )

    # refresh_token = create_access_token(
    #     data={
    #         "email": email,
    #         "user_uid": str(user.uid),
    #     },
    #     expires_delta=timedelta(days=int(Config.REFRESH_EXPIRY_DAYS)),
    #     refresh=True
    # )

    # content = {}
    #
    # if is_login_path:
    #     content["message"] = "login successfully"
    #     content["user_id"] = user.uid
    #     content["email"] = user.email
    #     content["access_token"] = access_token
    #     content["refresh_token"] = refresh_token
    # else:
    #     content["message"] = "signup successfully"
    #     content["user"] = jsonable_encoder(user)
    #     content["access_token"] = access_token
    #     content["refresh_token"] = refresh_token

    content = {
        "message": "login successfully" if is_login_path else "signup successfully",
        "access_token": access_token,
        "refresh_token": refresh_token,
        **(
            {
                "user_id": str(user.uid),
                "email": user.email
            }
            if is_login_path
            else {
                "user": jsonable_encoder(user)
            }
        )
    }

    return JSONResponse(
        content=content,
        status_code=status.HTTP_200_OK
    )
