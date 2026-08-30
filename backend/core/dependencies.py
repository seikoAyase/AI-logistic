# backend/core/dependencies.py

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import decode_token
from backend.db.base import get_db
from backend.users.models import User
from backend.users.repository import UserRepository
from backend.users.schemas import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")
db_dependency = Depends(get_db)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = db_dependency,
) -> User:
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise credentials_exception

    try:
        user_id = int(user_id_str)
    except ValueError:
        raise credentials_exception

    # АСИНХРОННЫЙ НЕБЛОКИРУЮЩИЙ ЗАПРОС К БД:
    repository = UserRepository(db)
    user = await repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user


user_dependency = Depends(get_current_user)