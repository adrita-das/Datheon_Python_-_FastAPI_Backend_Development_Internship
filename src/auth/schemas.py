from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_BCRYPT_PASSWORD_BYTES = 72


def password_within_bcrypt_limit(password: str) -> bool:
    try:
        return len(password.encode("utf-8")) <= MAX_BCRYPT_PASSWORD_BYTES
    except UnicodeEncodeError:
        return False


# ----------------- model & user ---------------#

class UserCreate(BaseModel):
    username: str = Field(min_length =3, max_length = 10)
    password: str = Field(min_length =8 , max_length = 20)

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        if "\x00" in password:
            raise ValueError("Password must not contain NUL characters")
        if not password_within_bcrypt_limit(password):
            raise ValueError("Password must be valid UTF-8 and no more than 72 bytes")
        return password
    
class UserOut(BaseModel):
    
    model_config = ConfigDict(from_attributes= True)
    id : int
    username: str
    role:Literal['user' , 'admin']   
    
class UserDB(UserOut):
    hashed_pwd :str


class Token(BaseModel):
    access_token: str
    token_type: str    
    
    
class BookCreate(BaseModel):
    book_title: str = Field(min_length=1, max_length=200)
    quantity: int = Field(ge=0, le=1000)
    price: float = Field(gt=0)


class OwnerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class BookOut(BookCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int


class BookDetail(BookOut):
    owner: OwnerOut     
    
