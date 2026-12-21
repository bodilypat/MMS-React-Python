# *************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/schemas/auth_schema.py
# *************************************************
from datetime import datetime
from pydantic import (  # pyright: ignore[reportMissingImports]
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)

# --------------------------------
# Base Models
# --------------------------------
class AuthBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class MessageResponse(AuthBaseModel):
    success: bool = True
    message: str

# --------------------------------
# User
# --------------------------------
class UserResponse(AuthBaseModel):
    id: int
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    phone: str | None = None
    role_id: int | None = None
    is_active: bool
    is_verified: bool
    last_login: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

# ------------------------------
# Login
# ------------------------------
class LoginRequest(AuthBaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128,
    )

class LoginResponse(AuthBaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

# ----------------------------------
# Refresh Token
# ----------------------------------
class RefreshTokenRequest(AuthBaseModel):
    refresh_token: str = Field(min_length=1, max_length=4096)

class TokenResponse(AuthBaseModel):
    access_token: str = Field(min_length=1, max_length=4096)
    refresh_token: str = Field(min_length=1, max_length=4096)
    token_type: str = "bearer"

# ----------------------------------
# Registration
# ----------------------------------
class RegisterRequest(AuthBaseModel):
    username: str = Field(
        min_length=3,
        max_length=50,
    )
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128,
    )
    first_name: str = Field(
        min_length=1,
        max_length=100,
    )
    last_name: str = Field(
        min_length=1,
        max_length=100,
    )
    phone: str | None = Field(
        default=None,
        max_length=20,
    )

class RegisterResponse(MessageResponse):
    id: int
    username: str
    email: EmailStr

# --------------------------------
# Forgot Password
# --------------------------------
class ForgotPasswordRequest(AuthBaseModel):
    email: EmailStr
class ResetPasswordRequest(AuthBaseModel):
    token: str = Field(min_length=1, max_length=4096)
    password: str = Field(
        min_length=8,
        max_length=128,
    )

class ChangePasswordRequest(AuthBaseModel):
    old_password: str = Field(
        min_length=8,
        max_length=128,
    )
    new_password: str = Field(
        min_length=8,
        max_length=128,
    )

# --------------------------------------
# Email Verification
# --------------------------------------
class VerifyEmailResponse(MessageResponse):
    pass
class ResendVerificationRequest(AuthBaseModel):
    email: EmailStr

# --------------------------------------
# Profile
# --------------------------------------
class UpdateProfileRequest(AuthBaseModel):
    first_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    last_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    phone: str | None = Field(
        default=None,
        max_length=20,
    )
