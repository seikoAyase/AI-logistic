from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import db_dependency, user_dependency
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
from backend.users.services import UserService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
form_dependency = Depends()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: AsyncSession = db_dependency):

    service = UserService(db)
    return await service.register(user_data)


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = form_dependency, db: AsyncSession = db_dependency):

    service = UserService(db)
    return await service.authenticate(email=form_data.username, password=form_data.password)


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(request: ForgotPasswordRequest, db: AsyncSession = db_dependency):
    
    service = UserService(db)
    await service.request_password_reset(request.email)
    return {"message": "If the email exists, a reset link has been sent"}


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(request: ResetPasswordRequest, db: AsyncSession = db_dependency):
    
    service = UserService(db)
    await service.reset_password(token=request.token, new_password=request.new_password)
    return {"message": "Password changed successfully"}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = user_dependency):
    
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_me(data: UserUpdate, db: AsyncSession = db_dependency, current_user: User = user_dependency):

    service = UserService(db)
    return await service.update_current(current_user, data)


@router.post("/me/password", response_model=MessageResponse)
async def change_password(data: PasswordChange, db: AsyncSession = db_dependency, current_user: User = user_dependency):

    service = UserService(db)
    await service.change_password(current_user, data)
    return {"message": "Password changed successfully"}


@router.get("", response_model=list[UserResponse])
async def list_users(active_only: bool = True, db: AsyncSession = db_dependency, current_user: User = user_dependency):
    
    service = UserService(db)
    return await service.list_users(current_user, active_only)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, data: UserAdminUpdate, db: AsyncSession = db_dependency, current_user: User = user_dependency):

    service = UserService(db)
    return await service.update_user(current_user, user_id, data)