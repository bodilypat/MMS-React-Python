# Medical Management System
# backend/app/dependencies.py 

import os
import importlib
from types import SimpleNamespace
from typing import Callable, Generator, Any

try:
    fastapi = importlib.import_module("fastapi")
    fastapi_security = importlib.import_module("fastapi.security")
    Depends = fastapi.Depends
    HTTPException = fastapi.HTTPException
    status = fastapi.status
    OAuth2PasswordBearer = fastapi_security.OAuth2PasswordBearer
except ImportError:
    class HTTPException(Exception):
        def __init__(self, status_code: int, detail: str = None, headers: dict = None):
            super().__init__(detail)
            self.status_code = status_code
            self.detail = detail
            self.headers = headers

    status = SimpleNamespace(
        HTTP_500_INTERNAL_SERVER_ERROR=500,
        HTTP_401_UNAUTHORIZED=401,
        HTTP_403_FORBIDDEN=403,
    )

    def Depends(dependency=None, *args, **kwargs):
        return dependency

    class OAuth2PasswordBearer:
        def __init__(self, tokenUrl: str = None):
            self.tokenUrl = tokenUrl

try:
    from .database import get_db
except ImportError:
    get_db = None

try:
    jose = importlib.import_module("jose")
    JWTError = jose.JWTError
    jwt = jose.jwt
except ImportError:
    JWTError = Exception
    jwt = None


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")


def get_database() -> Generator:
    """Provide a database session to protected routes."""
    if get_db is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database dependency is not configured",
        )

    yield from get_db()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db=Depends(get_database),
) -> Any:
    """Decode the access token and return the authenticated user."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if jwt is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication library is not configured",
        )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get("sub")
        if subject is None:
            raise credentials_error
    except (JWTError, ValueError, TypeError):
        raise credentials_error

    user = None
    try:
        from . import crud

        user = crud.get_user(db, user_id=int(subject))
    except (ImportError, AttributeError, ValueError, TypeError):
        if hasattr(db, "users"):
            try:
                user = db.users.find_one({"id": subject})
                if user is None:
                    user = db.users.find_one({"id": int(subject)})
            except (AttributeError, ValueError, TypeError):
                user = None

    if user is None:
        raise credentials_error
    return user


def get_current_active_user(current_user: Any = Depends(get_current_user)) -> Any:
    """Reject inactive users."""
    if isinstance(current_user, dict):
        is_active = current_user.get("is_active", True)
    else:
        is_active = getattr(current_user, "is_active", True)

    if is_active is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive account",
        )
    return current_user


def require_roles(*allowed_roles: str) -> Callable:
    """Require one of the specified roles for a route."""
    normalized_roles = {str(role).lower() for role in allowed_roles}

    def role_dependency(current_user: Any = Depends(get_current_active_user)) -> Any:
        role = getattr(current_user, "role", None)
        if role is None and isinstance(current_user, dict):
            role = current_user.get("role")

        if role is None or str(role).lower() not in normalized_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_dependency
