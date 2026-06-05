import os
from typing import Annotated
from fastapi import Body, Depends, APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.auth.model import AuthUserResponse, Token, User, CreateUser
from datetime import timedelta
from app.auth.service import authenticate_user, register_user
from app.database.core import SessionDep


router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


@router.post("/register",status_code=status.HTTP_201_CREATED, response_model=User)
async def create_user(
    form_data: Annotated[CreateUser, Body()],
    db: SessionDep
) -> User:
    try:        # Implement user registration logic here
        user = register_user(form_data, db)  # Assuming you have a database session available
        return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

@router.post("/login", response_model=AuthUserResponse)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: SessionDep
) -> AuthUserResponse:
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
