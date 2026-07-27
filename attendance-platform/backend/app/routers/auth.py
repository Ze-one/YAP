from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..auth import create_access_token, hash_fingerprint, verify_password
from ..database import get_db
from ..models import User
from ..schemas import LoginRequest, Token
router = APIRouter(prefix='/api/auth', tags=['auth'])
@router.post('/login', response_model=Token)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.email == payload.email.lower()))).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password): raise HTTPException(401, 'Invalid credentials')
    fp = hash_fingerprint(payload.device_fingerprint); user.device_fingerprint_hash = fp; await db.commit()
    return Token(access_token=create_access_token(user), role=user.role.value, device_fingerprint_hash=fp)
