from datetime import datetime

from sqlmodel import select

from sqlmodel.ext.asyncio.session import AsyncSession

from auth.models import User
from auth.schemas import UserCreateModel
from auth.utils import generate_password


class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)
        return result.first()


    async def get_user_exists(self, email: str, session: AsyncSession):
        user = await self.get_user_by_email(email, session)

        return True if user is not None else False


    def extract_user_name(self, email: str):
        username = email.split("@")[0]
        return username


    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        user_dict = user_data.model_dump()
        new_user = User(**user_dict)

        new_user.password = generate_password(user_data.password)
        new_user.username = self.extract_user_name(user_data.email)
        new_user.role = "user"

        session.add(new_user)
        await session.flush()  # Sends INSERT to DB, keeps transaction open
        await session.refresh(new_user)  # Refreshes generated attributes (uid, created_at)

        return new_user
