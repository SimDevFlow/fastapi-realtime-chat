from pydantic import BaseModel
from sqlmodel import SQLModel, Field

class Token(BaseModel):
    access_token: str
    refresh_token: str


class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class CreateUser(User):
    password: str

    
class Users(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=50)
    email: str = Field(index=True, unique=True, max_length=100)
    full_name: str = Field(max_length=100)
    disabled: bool | None = None
    hashed_password: str
    
class AuthUserResponse(BaseModel):
    user: User
    access_token: str
    refresh_token: str
    
class RefreshToken(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(index=True, foreign_key="users.id")
    refresh_token: str

class RefreshRequest(BaseModel):
    refresh_token: str