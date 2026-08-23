from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.security import get_password_hash, verify_password
from backend.users.enums import UserRole
from backend.users.models import User
from backend.users.schemas import PasswordChange, UserAdminUpdate, UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def get_current(self, current_user: User) -> User:
        return current_user

    def update_current(self, current_user: User, data: UserUpdate) -> User:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(current_user, field, value)
        self.db.commit()
        self.db.refresh(current_user)
        return current_user

    def change_password(self, current_user: User, data: PasswordChange) -> None:
        if not verify_password(data.current_password, current_user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
        current_user.hashed_password = get_password_hash(data.new_password)
        self.db.commit()

    def list_users(self, current_user: User, active_only: bool = True) -> list[User]:
        self._require_admin(current_user)
        query = self.db.query(User)
        if active_only:
            query = query.filter(User.is_active.is_(True))
        return query.order_by(User.created_at.desc()).all()

    def update_user(self, current_user: User, user_id: int, data: UserAdminUpdate) -> User:
        self._require_admin(current_user)
        user = self.db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        if user.id == current_user.id and data.is_active is False:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot deactivate yourself")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    @staticmethod
    def _require_admin(current_user: User) -> None:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
