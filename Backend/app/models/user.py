# Medical Management System 
# SQLAlchemy database entities and relationships 
# backend/app/models/user.py

from sqlalchemy import Boolean, Column, DateTime, Integer, String, func  # type: ignore[reportMissingImports]
from app.database import Base  # type: ignore[reportMissingImports]


class User(Base):
    """Account record for a Medical Management System user."""

    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(254), unique=True, nullable=False, index=True)
    # Allow storage of hashes from modern password-hashing algorithms.
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, server_default='1')
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


