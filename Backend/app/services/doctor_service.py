# *************************************
# File: app/services/doctor_service.py
# *************************************

from datetime import date
from uuid import UUID

from fastapi import HTTPException, status  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import Session  # pyright: ignore[reportMissingImports]

from ..schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorResponse,
    DoctorAvailabilityUpdate,
    DoctorScheduleUpdate,
)
from ..repositories.doctor_repository import DoctorRepository  # pyright: ignore[reportMissingImports]
from ..core.exceptions import NotFoundException, ForbiddenException


class DoctorService:
    """Doctor business rules and application workflow."""

    VALID_STATUSES = {"active", "inactive", "on_leave", "suspended"}
    WEEKDAYS = {
        "monday", "tuesday", "wednesday", "thursday",
        "friday", "saturday", "sunday",
    }

    @staticmethod
    def _bad_request(message: str) -> HTTPException:
        return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=message)

    @staticmethod
    def _get_doctor(db: Session, doctor_id: UUID):
        doctor = DoctorRepository.get_by_id(db, doctor_id)
        if not doctor:
            raise NotFoundException("Doctor")
        return doctor

    @staticmethod
    def _pagination(page: int, size: int) -> None:
        if page < 1:
            raise DoctorService._bad_request("Page must be greater than zero")
        if size < 1:
            raise DoctorService._bad_request("Size must be greater than zero")

    @staticmethod
    def _clean_text(value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @staticmethod
    def _status_value(value) -> str:
        if value is None:
            raise DoctorService._bad_request("Doctor status is required")
        result = getattr(value, "value", value)
        result = str(result).strip().lower()
        if result not in DoctorService.VALID_STATUSES:
            raise DoctorService._bad_request(
                "Status must be one of: active, inactive, on_leave, suspended"
            )
        return result

    @staticmethod
    def _validate_joined_at(joined_at) -> None:
        if joined_at and joined_at > date.today():
            raise DoctorService._bad_request("Joined date cannot be in the future")

    @staticmethod
    def _validate_schedule(payload: DoctorScheduleUpdate):
        schedule = getattr(payload, "schedule", None)
        if not isinstance(schedule, dict):
            raise DoctorService._bad_request("Schedule must be a dictionary of weekdays")

        normalized = {}
        for day, slots in schedule.items():
            day_name = str(day).strip().lower()
            if day_name not in DoctorService.WEEKDAYS:
                raise DoctorService._bad_request(f"Invalid schedule day: {day}")
            if not isinstance(slots, list):
                raise DoctorService._bad_request(f"Schedule for {day_name} must be a list")

            normalized_slots = []
            for slot in slots:
                start = getattr(slot, "start_time", None)
                end = getattr(slot, "end_time", None)
                if isinstance(slot, dict):
                    start = slot.get("start_time")
                    end = slot.get("end_time")
                if start is None or end is None:
                    raise DoctorService._bad_request("Every time slot requires start_time and end_time")
                if start >= end:
                    raise DoctorService._bad_request(
                        f"Start time must be before end time for {day_name}"
                    )

                for previous in normalized_slots:
                    previous_start = getattr(previous, "start_time", previous.get("start_time") if isinstance(previous, dict) else None)
                    previous_end = getattr(previous, "end_time", previous.get("end_time") if isinstance(previous, dict) else None)
                    if start < previous_end and previous_start < end:
                        raise DoctorService._bad_request(f"Overlapping time slots are not allowed for {day_name}")

                normalized_slots.append(slot)
            normalized[day_name] = normalized_slots

        if hasattr(payload, "schedule"):
            payload.schedule = normalized
        return payload

    @staticmethod
    def create_doctor(db: Session, payload: DoctorCreate) -> DoctorResponse:
        payload.first_name = DoctorService._clean_text(payload.first_name)
        payload.last_name = DoctorService._clean_text(payload.last_name)
        payload.specialization = DoctorService._clean_text(payload.specialization)
        payload.department = DoctorService._clean_text(payload.department)
        payload.phone_number = DoctorService._clean_text(payload.phone_number)
        payload.license_number = DoctorService._clean_text(payload.license_number)

        if not payload.specialization:
            raise DoctorService._bad_request("Specialization is required")
        if not payload.license_number:
            raise DoctorService._bad_request("License number is required")
        if payload.consultation_fee is not None and payload.consultation_fee < 0:
            raise DoctorService._bad_request("Consultation fee cannot be negative")
        DoctorService._validate_joined_at(payload.joined_at)

        doctor = DoctorRepository.create(db, payload)
        return DoctorResponse.model_validate(doctor)

    @staticmethod
    def get_doctor(db: Session, doctor_id: UUID) -> DoctorResponse:
        doctor = DoctorService._get_doctor(db, doctor_id)
        return DoctorResponse.model_validate(doctor)

    @staticmethod
    def get_doctors(db: Session, page: int = 1, size: int = 10,
                    search: str | None = None, specialization: str | None = None,
                    department: str | None = None, status: str | None = None,
                    available: bool | None = None):
        DoctorService._pagination(page, size)

        if specialization:
            specialization = specialization.strip() or None
        if department:
            department = department.strip() or None
        if search:
            search = search.strip() or None
        if status:
            status = DoctorService._status_value(status)

        doctors, total = DoctorRepository.get_all(
            db=db, page=page, size=size, search=search,
            specialization=specialization, department=department,
            status=status, available=available,
        )
        return {
            "items": [DoctorResponse.model_validate(doctor) for doctor in doctors],
            "page": page,
            "size": size,
            "total": total,
        }

    @staticmethod
    def search(db: Session, keyword: str):
        keyword = keyword.strip()
        if not keyword:
            raise DoctorService._bad_request("Search keyword is required")
        doctors = DoctorRepository.search(db, keyword)
        return [DoctorResponse.model_validate(doctor) for doctor in doctors]

    @staticmethod
    def update_doctor(db: Session, doctor_id: UUID, payload: DoctorUpdate) -> DoctorResponse:
        doctor = DoctorService._get_doctor(db, doctor_id)

        for field_name in (
            "first_name", "last_name", "specialization", "department", "phone_number",
        ):
            value = getattr(payload, field_name, None)
            if value is not None:
                cleaned = DoctorService._clean_text(value)
                if not cleaned:
                    raise DoctorService._bad_request(f"{field_name} cannot be empty")
                setattr(payload, field_name, cleaned)

        if payload.consultation_fee is not None and payload.consultation_fee < 0:
            raise DoctorService._bad_request("Consultation fee cannot be negative")
        DoctorService._validate_joined_at(payload.joined_at)

        doctor = DoctorRepository.update(db, doctor, payload)
        return DoctorResponse.model_validate(doctor)

    @staticmethod
    def update_status(db: Session, doctor_id: UUID, status_value: str):
        doctor = DoctorService._get_doctor(db, doctor_id)
        new_status = DoctorService._status_value(status_value)

        if new_status != "active":
            doctor.is_available = False
        doctor.status = new_status

        db.commit()
        db.refresh(doctor)
        return DoctorResponse.model_validate(doctor)

    @staticmethod
    def update_availability(db: Session, doctor_id: UUID,
                            payload: DoctorAvailabilityUpdate):
        doctor = DoctorService._get_doctor(db, doctor_id)

        is_available = getattr(payload, "available", None)
        if is_available is None:
            is_available = getattr(payload, "is_available", None)
        if is_available is None:
            raise DoctorService._bad_request("Availability value is required")

        doctor_status = getattr(doctor.status, "value", doctor.status)
        if is_available and str(doctor_status).lower() != "active":
            raise ForbiddenException("Only active doctors can be available")

        doctor.is_available = bool(is_available)
        db.commit()
        db.refresh(doctor)
        return DoctorResponse.model_validate(doctor)

    @staticmethod
    def delete_doctor(db: Session, doctor_id: UUID):
        doctor = DoctorService._get_doctor(db, doctor_id)
        return DoctorRepository.delete(db, doctor)

    @staticmethod
    def get_schedule(db: Session, doctor_id: UUID):
        DoctorService._get_doctor(db, doctor_id)
        return DoctorRepository.get_schedule(db, doctor_id)

    @staticmethod
    def update_schedule(db: Session, doctor_id: UUID, payload: DoctorScheduleUpdate):
        DoctorService._get_doctor(db, doctor_id)
        payload = DoctorService._validate_schedule(payload)
        return DoctorRepository.update_schedule(db, doctor_id, payload)

    @staticmethod
    def get_patients(db: Session, doctor_id: UUID, page: int, size: int):
        DoctorService._pagination(page, size)
        DoctorService._get_doctor(db, doctor_id)
        return DoctorRepository.get_patients(db, doctor_id, page, size)

    @staticmethod
    def get_appointments(db: Session, doctor_id: UUID, page: int, size: int):
        DoctorService._pagination(page, size)
        DoctorService._get_doctor(db, doctor_id)
        return DoctorRepository.get_appointments(db, doctor_id, page, size)

