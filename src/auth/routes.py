from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Request
from src.limit import limiter

from src.auth.schemas import Token, UserCreate, UserOut, password_within_bcrypt_limit
from src.auth.security import (
    create_access_token,
    get_current_user,
    hash_pwd,
    verify_pwd,
)

from src.database import get_db
from src.models import User

router = APIRouter(tags=["auth"])
# next_user_id = 1


@router.post("/register", response_model=UserOut, status_code=201)
@limiter.limit("10/minute")
async def register(request: Request, data: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(User). where(User.username == data.username))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    user = User(username=data.username, hashed_pwd=hash_pwd(data.password), role="user")
    db.add(user)
    
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="User already taken")
    return user

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    
    result = await db.execute(select(User).where(User.username == form.username))
    user = result.scalar_one_or_none()
    if (
        user is None
        or "\x00" in form.password
        or not password_within_bcrypt_limit(form.password)
        or not verify_pwd(form.password, user.hashed_pwd)
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(user.username, user.role)
    return Token(access_token=token, token_type="bearer")


@router.get("/users/me", response_model=UserOut)
async def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user