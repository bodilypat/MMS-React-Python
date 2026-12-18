# **************************************
# File: app/services/patient_service.py
# **************************************

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

from ..schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientResponse,
    PatientListResponse,
)

from ..repositories.patient_repository import PatientRepository

from ..core.exceptions import (
    NotFoundException,
    ConflictException,
)

class PatientService:
    """Patient business logic and application rules."""

    MAX_PAGE_LIMIT = 100

    def __init__(self, db: Session):
        self.repository = PatientRepository(db)

    @staticmethod
    def _validate_patient_id(patient_id: int) -> None:
        if not isinstance(patient_id, int) or isinstance(patient_id, bool) or patient_id < 1:
            raise ValueError("Patient id must be a positive integer")

    @staticmethod
    def _normalize_email(email: str) -> str:
        normalized = email.strip().lower()
        if not normalized:
            raise ValueError("Patient email is required")
        return normalized

    @classmethod
    def _validate_pagination(cls, page: int, limit: int) -> None:
        if not isinstance(page, int) or isinstance(page, bool) or page < 1:
            raise ValueError("Page must be a positive integer")
        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit < 1
            or limit > cls.MAX_PAGE_LIMIT
        ):
            raise ValueError(
                f"Limit must be an integer between 1 and {cls.MAX_PAGE_LIMIT}"
            )

    @staticmethod
    def _normalize_optional_text(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None

    # ----------------
    # CREATE PATIENT
    # ----------------

    def create_patient(self, patient_data: PatientCreate) -> PatientResponse:
        normalized_email = self._normalize_email(patient_data.email)

        existing_patient = self.repository.get_by_email(normalized_email)
        if existing_patient:
            raise ConflictException("Patient email already exists")

        # Keep the stored email consistent and normalized across create/update.
        normalized_data = patient_data.model_copy(
            update={"email": normalized_email}
        )
        patient = self.repository.create(normalized_data)
        return PatientResponse.model_validate(patient)

    # -------------------
    # GET PATIENT BY ID
    # -------------------

    def get_patient_by_id(self, patient_id: int) -> PatientResponse:
        self._validate_patient_id(patient_id)

        patient = self.repository.get_by_id(patient_id)
        if not patient:
            raise NotFoundException("Patient not found")

        return PatientResponse.model_validate(patient)

    # ------------------
    # GET PATIENT LIST
    # ------------------

    def get_patients(
        self,
        search: Optional[str] = None,
        gender: Optional[str] = None,
        blood_group: Optional[str] = None,
        page: int = 1,
        limit: int = 10,
    ):
        self._validate_pagination(page, limit)

        search = self._normalize_optional_text(search)
        gender = self._normalize_optional_text(gender)
        blood_group = self._normalize_optional_text(blood_group)

        patients, total = self.repository.get_all(
            search=search,
            gender=gender,
            blood_group=blood_group,
            page=page,
            limit=limit,
        )

        return PatientListResponse(
            items=[PatientResponse.model_validate(patient) for patient in patients],
            pagination={
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            },
        )

    # ----------------
    # UPDATE PATIENT
    # ---------------

    def update_patient(
        self,
        patient_id: int,
        patient_data: PatientUpdate,
    ) -> PatientResponse:
        self._validate_patient_id(patient_id)

        patient = self.repository.get_by_id(patient_id)
        if not patient:
            raise NotFoundException("Patient not found")

        update_data = patient_data.model_dump(exclude_unset=True)

        if "email" in update_data:
            normalized_email = self._normalize_email(update_data["email"])
            existing = self.repository.get_by_email(normalized_email)
            if existing and existing.id != patient_id:
                raise ConflictException("Email already used")
            update_data["email"] = normalized_email

        for field in ("gender", "blood_group"):
            if field in update_data:
                update_data[field] = self._normalize_optional_text(update_data[field])

        updated_patient = self.repository.update(patient, update_data)
        return PatientResponse.model_validate(updated_patient)

    # ----------------
    # DELETE PATIENT
    # ----------------

    def delete_patient(self, patient_id: int) -> bool:
        self._validate_patient_id(patient_id)

        patient = self.repository.get_by_id(patient_id)
        if not patient:
            raise NotFoundException("Patient not found")

        self.repository.delete(patient)
        return True

    # ----------------
    # SEARCH PATIENTS
    # ----------------

    def search_patients(self, keyword: str):
        keyword = self._normalize_optional_text(keyword)
        if keyword is None:
            raise ValueError("Search keyword is required")

        patients = self.repository.search(keyword)
        return [PatientResponse.model_validate(patient) for patient in patients]

    # -----------
    # STATISTICS
    # -----------

    def get_statistics(self):
        return self.repository.statistics()
