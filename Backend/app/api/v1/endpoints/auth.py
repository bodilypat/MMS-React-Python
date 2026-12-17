# Medical Management System
# REST API endpoints
# app/api/v1/endpoints/auth.py

# pyright: reportMissingImports=false

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ....schemas import Token, UserLogin
from ....models.user import User
from ....code.database import get_db
from ....core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user,
)

router = APIRouter()


class ChangePasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=8, max_length=128)


def create_token(user: User) -> Token:
    access_token = create_access_token(data={"sub": user.username, "role": user.role})
    return Token(access_token=access_token, token_type="bearer")


@router.post("/login", response_model=Token)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    username = user_login.username.strip()
    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(user_login.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return create_token(user)


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_login: UserLogin, db: Session = Depends(get_db)):
    username = user_login.username.strip()
    if not username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username is required")

    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered",
        )

    new_user = User(
        username=username,
        password_hash=get_password_hash(user_login.password),
        role="staff",
    )

    db.add(new_user)
    try:
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise

    return create_token(new_user)


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    password_request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if verify_password(password_request.new_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password",
        )

    current_user.password_hash = get_password_hash(password_request.new_password)

    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        raise

    return {"message": "Password changed successfully"}


@router.post("/logout", dependencies=[Depends(get_current_user)])
def logout():
    # JWTs are stateless, so revocation requires a token blacklist.
    # Returning an explicit response also avoids implying that logout is stateful.
    return {"message": "Successfully logged out"}


