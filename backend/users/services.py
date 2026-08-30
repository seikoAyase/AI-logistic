from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import (
    get_password_hash, 
    verify_password,
    create_password_reset_token, 
    decode_password_reset_token, 
    create_access_token)
from backend.users.repository import UserRepository
from backend.users.enums import UserRole
from backend.users.models import User
from backend.users.schemas import (
    PasswordChange, 
    UserAdminUpdate, 
    UserUpdate,
    UserRegister)


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repository = UserRepository(db)

    async def register(self, data: UserRegister) -> User:
        existing_user = await self.user_repository.get_by_email(data.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Email already registered")
        new_user = User(
            email=data.email,
            hashed_password=get_password_hash(data.password),
            full_name=data.full_name,
            role=UserRole.CUSTOMER,
        )

        self.user_repository.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        return new_user

    async def authenticate(self, email: str, password: str) -> dict:
        user = await self.user_repository.get_by_email(email)

        if not user or not user.is_active or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = create_access_token(data={"sub": str(user.id)})
        return {
            "access_token": access_token,
            "token_type": "bearer",
        }

    async def update_current(self, current_user: User, data: UserUpdate) -> User:

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(current_user, field, value)

        await self.db.commit()
        await self.db.refresh(current_user)
        return current_user

    async def change_password(self, current_user: User, data: PasswordChange) -> None:

        if not verify_password(data.current_password, current_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )
        current_user.hashed_password = get_password_hash(data.new_password)
        await self.db.commit()

    async def request_password_reset(self, email: str) -> None:

        user = await self.repository.get_by_email(email)
        if user:
            reset_token = create_password_reset_token(user.id)
            # В будущем: фоновая отправка на почту через BackgroundTasks
            print(f"[AUTH] Password reset token for {email}: {reset_token}")

    async def reset_password(self, token: str, new_password: str) -> None:

        user_id = decode_password_reset_token(token)
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token",
            )
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User not found",
            )
        user.hashed_password = get_password_hash(new_password)
        await self.db.commit()

    async def list_users(self, current_user: User, active_only: bool = True) -> list[User]:
        self._require_admin(current_user)
        return await self.repository.list_users(active_only=active_only)
    
    async def update_user(self, current_user: User, user_id: int, data: UserAdminUpdate) -> User:
        self._require_admin(current_user)
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        if user.id == current_user.id and data.is_active is False:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot deactivate yourself")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    @staticmethod
    def _require_admin(current_user: User) -> None:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
