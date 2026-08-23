from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.core.security import (
    create_access_token,
    decode_token,
    get_password_hash,
    verify_password,
    create_password_reset_token,
    decode_password_reset_token,
)
from backend.db.base import get_db
from backend.users.models import User
from backend.users.schemas import (
    ForgotPasswordRequest,
    MessageResponse,
    PasswordChange,
    ResetPasswordRequest,
    TokenResponse,
    UserAdminUpdate,
    UserRegister,
    UserResponse,
    UserUpdate,
)
from backend.core.dependencies import get_current_user
from backend.users.services import UserService


router = APIRouter(prefix="/api/auth", tags=["authentification"])
db_dependency = Depends(get_db)
form_dependency = Depends()
user_dependency = Depends(get_current_user)


@router.post("/register", response_model=UserResponse)
def register(user_data: UserRegister, db: Session = db_dependency):
    """register new user"""
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email = user_data.email,
        hashed_password = hashed_password,
        full_name = user_data.full_name)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login", response_model=TokenResponse)
def login(form_data:OAuth2PasswordRequestForm = form_dependency, db: Session = db_dependency):
    """user authentification
        returns access token
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not user.is_active or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                            detail="Incorrect email or password", 
                            headers={"WWW-Authenticate": "Bearer"})
    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(request: ForgotPasswordRequest, db: Session = db_dependency):
    """reset password using email"""
    user = db.query(User).filter(User.email == request.email).first()

    # Не сообщаем, существует email или нет.
    if user is None:
        return {"message": "If the email exists, a reset link has been sent!!!"}

    reset_token = create_password_reset_token(user.id)

    # Пока email не подключён — временно выведи токен.
    print("Password reset token:", reset_token)

    return {
        "message": "If the email exists, a reset link has been sent"
    }

@router.post("/reset-password", response_model=MessageResponse)
def reset_password(request: ResetPasswordRequest, db: Session = db_dependency):
    user_id = decode_password_reset_token(request.token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token!"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or expired reset token"
                )
    user.hashed_password = get_password_hash(request.new_password)

    db.commit()

    return {"message": "Password changed successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = user_dependency):
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_me(data: UserUpdate, db: Session = db_dependency, current_user: User = user_dependency):
    return UserService(db).update_current(current_user, data)


@router.post("/me/password", response_model=MessageResponse)
def change_password(data: PasswordChange, db: Session = db_dependency, current_user: User = user_dependency):
    UserService(db).change_password(current_user, data)
    return {"message": "Password changed successfully"}


@router.get("", response_model=list[UserResponse])
def list_users(
    active_only: bool = True,
    db: Session = db_dependency,
    current_user: User = user_dependency,
):
    return UserService(db).list_users(current_user, active_only)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserAdminUpdate,
    db: Session = db_dependency,
    current_user: User = user_dependency,
):
    return UserService(db).update_user(current_user, user_id, data)