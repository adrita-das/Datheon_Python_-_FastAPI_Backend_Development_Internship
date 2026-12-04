from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from src.auth.schemas import Token, UserCreate, UserDB, UserOut, password_within_bcrypt_limit
from src.auth.security import (
    create_access_token,
    get_current_user,
    hash_pwd,
    users,
    verify_pwd,
)

router = APIRouter(tags=["auth"])
next_user_id = 1


@router.post("/register", response_model=UserOut, status_code=201)
async def register(data: UserCreate):
    global next_user_id
    if data.username in users:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    role = 'admin' if not users else 'user'
    user = UserDB(
        id=next_user_id,
        username=data.username,
        role="user",
        hashed_pwd=hash_pwd(data.password),
    )
    users[data.username] = user
    next_user_id += 1
    return user


@router.post("/login", response_model=Token)
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = users.get(form.username)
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
async def read_me(current_user: Annotated[UserDB, Depends(get_current_user)]):
    return current_user