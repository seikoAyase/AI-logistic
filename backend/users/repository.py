from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.users.models import User

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db =db

    async def get_by_id(self, user_id: int) -> User | None: 
        stmt = select(User).where(User.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_users(self, active_only: bool = True) -> list[User]:
        stmt = select(User).order_by(User.created_at.desc())
        if active_only:
            stmt = stmt.where(User.is_active.is_(True)
                              )
        result = await self.db.execute(stmt)
        return result.scalar().all()

    def add(self, user: User) -> User:
        self.db.add(user)
        return user
    