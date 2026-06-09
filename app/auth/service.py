from datetime import datetime, timedelta, timezone
from typing import Annotated
from fastapi import Depends
import jwt
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlmodel import Session, select

from app.auth.model import AuthUserResponse, CreateUser, RefreshToken, User, Users
from app.config import ALGORITHM, SECRET_KEY
from app.database.core import SessionDep


password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")

security = HTTPBearer()

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)


def register_user(user: CreateUser, db: Session) -> User:
    # Implement user registration logic here
    create_user = Users(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        disabled=user.disabled,
        hashed_password=get_password_hash(user.password),
    )
    db.add(create_user)
    db.commit()
    db.refresh(create_user)
    return User(
        username=create_user.username,
        email=create_user.email,
        full_name=create_user.full_name,
        disabled=create_user.disabled
    )

def authenticate_user(username: str, password: str, db: Session) -> AuthUserResponse | None:
    user = db.exec(select(Users).where(Users.username == username)).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return AuthUserResponse(
        user=User(
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            disabled=user.disabled
        ),
            access_token=create_access_token(data={"sub": str(user.id)}),
            refresh_token=create_refresh_token(user.id, db)
    )

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(user_id: int, db: Session) -> str:
    refresh_token = jwt.encode(
        {"user_id": str(user_id), "exp": datetime.now(timezone.utc) + timedelta(days=7)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    # Store the refresh token in the database
    db.add(RefreshToken(user_id=user_id, refresh_token=refresh_token))
    db.commit()
    return refresh_token

def verify_refresh_token(token: str, db: Session) -> int | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            return None
        # Check if the refresh token exists in the database
        db_token = db.exec(select(RefreshToken).where(RefreshToken.refresh_token == token)).first()
        if db_token is None:
            return None
        db.delete(db_token)  # Invalidate the used refresh token
        db.commit()
        create_refresh_token(user_id, db)
        return user_id
    except jwt.PyJWTError:
        return None

def get_current_user(token: Annotated[HTTPAuthorizationCredentials, Depends(security)], db: SessionDep) -> User | None:
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            return None
        user = db.exec(select(Users).where(Users.id == user_id)).first()
        if user is None:
            return None
        return User(
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            disabled=user.disabled
        )
    except jwt.PyJWTError:
        return None