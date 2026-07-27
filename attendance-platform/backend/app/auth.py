import hashlib
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .config import get_settings
from .database import get_db
from .models import User, UserRole

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')

def hash_password(password: str) -> str: return pwd_context.hash(password)
def verify_password(password: str, hashed: str) -> bool: return pwd_context.verify(password, hashed)
def hash_fingerprint(value: str) -> str: return hashlib.sha256(value.encode()).hexdigest()

def create_access_token(user: User) -> str:
    s = get_settings(); exp = datetime.now(timezone.utc) + timedelta(minutes=s.access_token_minutes)
    return jwt.encode({'sub': str(user.id), 'role': user.role.value, 'exp': exp}, s.secret_key, algorithm=s.jwt_algorithm)

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    s = get_settings()
    try:
        payload = jwt.decode(token, s.secret_key, algorithms=[s.jwt_algorithm]); user_id = int(payload['sub'])
    except Exception as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Invalid or expired token') from exc
    user = await db.get(User, user_id)
    if not user or not user.is_active: raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Inactive account')
    return user

def require_role(*roles: UserRole):
    async def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles: raise HTTPException(status.HTTP_403_FORBIDDEN, 'Insufficient privileges')
        return user
    return checker
