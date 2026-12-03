from pydantic import BaseModel, ConfigDict, EmailStr, Field

from datetime import datetime

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(ge=0, le=120)


class UserUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(ge=0, le=120)


class UserRegister(UserCreate):
    password: str = Field(min_length=8, max_length=72)


class User(UserCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
    role: str = "user"


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    body: str = Field(min_length=1, max_length=1000)


class BulkPostsCreate(BaseModel):
    user_id: int
    posts: list[PostCreate] = Field(min_length=1)


class PostRead(BaseModel):
    id: int
    user_id: int
    title: str
    body: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PostWithAuthor(PostRead):
    author_name: str