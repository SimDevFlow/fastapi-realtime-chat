from datetime import datetime, timedelta, timezone
import jwt
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlmodel import Session, select

from app.auth.model import AuthUserResponse, CreateUser, User, UserInDB
from app.config import ALGORITHM, SECRET_KEY


password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)


def register_user(user: CreateUser, db: Session) -> User:
    # Implement user registration logic here
    create_user = UserInDB(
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
    user = db.exec(select(UserInDB).where(UserInDB.username == username)).first()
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
        access_token=create_access_token(data={"sub": user.username, "id": user.id}),
        token_type="bearer"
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