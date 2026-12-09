import os
from datetime import datetime, timedelta, timezone
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import SessionLocal, get_db
# from src.auth.schemas import UserDB
from src.models import User


#----------- load secrets -----------#
load_dotenv()
secret_key = os.getenv('SECRET_KEY', '')

if not secret_key:
    raise RuntimeError('SECRET_KEY is missing.')

algorithm = "HS256"
access_token_expire_minutes = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', 30))

admin_username = os.getenv("ADMIN_USERNAME", "admin1")
admin_password = os.getenv("ADMIN_PASSWORD", "admin1234")

#------------------ password hash -------------------#

pwd_context = CryptContext(schemes=['bcrypt'], deprecated ='auto')

def hash_pwd(password : str) -> str:
    return pwd_context.hash(password)

def verify_pwd(plain_pwd : str, hashed_pwd: str) -> bool:
    return pwd_context.verify(plain_pwd, hashed_pwd)

# -------------- token --------#


oauth2_scheme = OAuth2PasswordBearer(tokenUrl = 'login')

def create_access_token(username : str, role :str ) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes= access_token_expire_minutes)
    payload = {'sub' : username , 'role' : role, 'exp' : expire}
    return jwt.encode(payload, secret_key , algorithm = algorithm)  


# ------------- dependency ----------------#

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
)-> User:
    credentials_error = HTTPException(
        status_code=401,
        detail= 'Invalid or expired token',
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        username = payload.get("sub")
        
    except JWTError:
        raise credentials_error
    
    if username is None:
        raise credentials_error
    
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_error
    return user

async def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

async def seed_admin() -> None:
    async with SessionLocal() as db:
        result = await db.execute(select(User).where(User.username == admin_username))
        if result.scalar_one_or_none() is None:
            db.add(User(username=admin_username, hashed_pwd=hash_pwd(admin_password), role="admin"))
            await db.commit()