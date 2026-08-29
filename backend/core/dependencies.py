from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.core.security import decode_token
from backend.db.base import get_db
from backend.users.models import User
from backend.users.schemas import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")
oauth2_scheme_dependency = Depends(oauth2_scheme)
db_dependency = Depends(get_db)

async def get_current_user(token: str = oauth2_scheme_dependency, db: Session = db_dependency) -> User:
    """dependencies to get current user from token
        used to secure endpoints
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    token_data = TokenData(id=int(user_id))

    user = db.query(User).filter(User.id == token_data.id).first()
    if user is None or not user.is_active:
        raise credentials_exception

    return user

user_dependency = Depends(get_current_user)