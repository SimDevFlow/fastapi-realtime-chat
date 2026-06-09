import os
from typing import Annotated
from fastapi import Body, Depends, APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.auth.model import AuthUserResponse, RefreshRequest, Token, User, CreateUser
from datetime import timedelta
from app.auth.service import authenticate_user, create_access_token, create_refresh_token, register_user, verify_refresh_token,get_current_user
from app.database.core import SessionDep
from app.logging import ApiResponses, ErrorResponse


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
    auth_response = authenticate_user(form_data.username, form_data.password, db)
    if not auth_response:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth_response

@router.post("/refresh", response_model=Token, status_code=status.HTTP_200_OK,responses=ApiResponses.COMMON)
async def refresh_token(
    refresh_request: Annotated[RefreshRequest, Body()],
    db: SessionDep
) -> Token:
    user_id = verify_refresh_token(refresh_request.refresh_token, db)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    new_access_token = create_access_token(data={"sub": user_id})
    new_refresh_token = create_refresh_token(user_id, db)
    return Token(access_token=new_access_token, refresh_token=new_refresh_token)


@router.post("/me", response_model=User, status_code=status.HTTP_200_OK, responses=ApiResponses.COMMON)
async def get_current_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user