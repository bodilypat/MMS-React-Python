# app/services/prescription_service.py

from uuid import UUID

from ..core.exceptions import (
    NotFoundException,
    ValidationException,
)

from ..repositories.prescription_repository import (
    PrescriptionRepository,
)

from ..schemas.prescription import (
    PrescriptionCreate,
    PrescriptionUpdate,
    PrescriptionStatus,
)

class PrescriptionService:

    def __init__(
        self,
        repository: PrescriptionRepository,
    ):
        self.repository = repository

    async def create_prescription(
        self,
        payload: PrescriptionCreate,
    ):
        medication_name = getattr(payload, "medication_name", None)
        patient_id = getattr(payload, "patient_id", None)

        if patient_id is None:
            raise ValidationException("A patient is required.")

        if medication_name is None or not str(medication_name).strip():
            raise ValidationException("Medication name is required.")

        dosage = getattr(payload, "dosage", None)
        if dosage is not None and not str(dosage).strip():
            raise ValidationException("Dosage cannot be blank.")

        duplicate = self.repository.find_active_prescription(
            patient_id=patient_id,
            medication_name=str(medication_name).strip(),
        )

        if duplicate:
            raise ValidationException(
                "An active prescription already exists for this patient and medication."
            )

        normalized_payload = payload
        medication_attribute = getattr(payload, "medication_name", None)
        if hasattr(payload, "model_copy"):
            normalized_payload = payload.model_copy(
                update={"medication_name": str(medication_attribute).strip()}
            )
        elif hasattr(payload, "copy"):
            normalized_payload = payload.copy(
                update={"medication_name": str(medication_attribute).strip()}
            )

        return self.repository.create(normalized_payload)

    async def get_prescriptions(
        self,
        *,
        page: int = 1,
        size: int = 10,
        patient_id: UUID | None = None,
        doctor_id: UUID | None = None,
    ):
        return self.repository.get_all(
            page=page,
            size=size,
            patient_id=patient_id,
            doctor_id=doctor_id,
        )

    async def get_prescription(
        self,
        prescription_id: UUID,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        return prescription

    async def update_prescription(
        self,
        prescription_id: UUID,
        payload: PrescriptionUpdate,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        return self.repository.update(
            prescription,
            payload,
        )

    async def update_status(
        self,
        prescription_id: UUID,
        status: PrescriptionStatus,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        return self.repository.update_status(
            prescription,
            status,
        )

    async def delete_prescription(
        self,
        prescription_id: UUID,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        self.repository.delete(prescription)

    async def get_patient_prescriptions(
        self,
        patient_id: UUID,
        page: int,
        size: int,
    ):
        return self.repository.get_by_patient(
            patient_id,
            page,
            size,
        )

    async def get_doctor_prescriptions(
        self,
        doctor_id: UUID,
        page: int,
        size: int,
    ):
        return self.repository.get_by_doctor(
            doctor_id,
            page,
            size,
        )

    async def download_prescription(
        self,
        prescription_id: UUID,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        return prescription

    async def print_prescription(
        self,
        prescription_id: UUID,
    ):
        prescription = self.repository.get_by_id(
            prescription_id
        )

        if prescription is None:
            raise NotFoundException(
                "Prescription not found."
            )

        return prescription