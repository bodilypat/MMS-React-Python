# Medical Management System 
# REST API endpoints 
# backend/app/api/v1/endpoints/settings.py

"""REST API endpoints for clinic-wide application settings."""

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

router = APIRouter(prefix="/settings", tags=["settings"])


class Settings(BaseModel):
	"""Non-sensitive settings used to configure clinic workflows."""

	clinic_name: str = Field(default="Medical Management System", min_length=1, max_length=120)
	timezone: str = Field(default="UTC", min_length=1, max_length=64)
	date_format: Literal["YYYY-MM-DD", "DD/MM/YYYY", "MM/DD/YYYY"] = "YYYY-MM-DD"
	default_appointment_duration_minutes: int = Field(default=30, ge=5, le=480)
	email_notifications_enabled: bool = True


class SettingsUpdate(BaseModel):
	"""Fields that may be changed without replacing the complete settings."""

	model_config = ConfigDict(extra="forbid")

	clinic_name: str | None = Field(default=None, min_length=1, max_length=120)
	timezone: str | None = Field(default=None, min_length=1, max_length=64)
	date_format: Literal["YYYY-MM-DD", "DD/MM/YYYY", "MM/DD/YYYY"] | None = None
	default_appointment_duration_minutes: int | None = Field(default=None, ge=5, le=480)
	email_notifications_enabled: bool | None = None


# Replace with persistent storage when connecting this router to the application's
# settings repository. This keeps the endpoint usable in a standalone setup.
_settings = Settings()


@router.get("", response_model=Settings)
def get_settings() -> Settings:
	"""Return the current clinic settings."""
	return _settings


@router.put("", response_model=Settings)
def update_settings(settings: Settings) -> Settings:
	"""Replace all clinic settings after validating the submitted values."""
	global _settings
	_settings = settings
	return _settings


@router.patch("", response_model=Settings)
def patch_settings(update: SettingsUpdate) -> Settings:
	"""Update only the provided clinic settings."""
	global _settings
	changes = update.model_dump(exclude_unset=True)
	if not changes:
		raise HTTPException(status_code=400, detail="At least one setting must be provided")
	_settings = _settings.model_copy(update=changes)
	return _settings
