from datetime import datetime, timedelta, timezone

from fastapi import Depends
from fastapi.security import HTTPBasic, OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from backend.core.config import settings
from backend.db.base import get_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")

def get_password_hash(password:str):
    """hashing password"""
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    """Password checking"""
    return pwd_context.verify(plain_password, hashed_password)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = settings.password_reset_token_expire_minutes

security = HTTPBasic()
db_dependency = Depends(get_db)
oauth2_scheme_dependency = Depends(oauth2_scheme)
security_dependency = Depends(security)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Creating access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

def decode_token(token: str):
    """Decoding token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    
    except JWTError:
        return None

def create_password_reset_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)

    payload = {"sub": str(user_id),
                "type": "password_reset",
                "exp": expire}

    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

def decode_password_reset_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("type") != "password_reset":
            return None

        user_id = payload.get("sub")

        if user_id is None:
            return None

        return int(user_id)

    except (JWTError, ValueError, TypeError):
        return None
