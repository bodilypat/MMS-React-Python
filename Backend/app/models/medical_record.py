# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# backend/app/models/medical_record.py
# *************************************************

from tortoise import fields  # type: ignore[import-not-found]

from app.models.base_model import BaseModel  # type: ignore[import-not-found]


class MedicalRecord(BaseModel):
    """A patient's diagnosis and treatment record created by a doctor."""

    id = fields.IntField(pk=True)
    patient = fields.ForeignKeyField(
        "models.Patient",
        related_name="medical_records",
        on_delete=fields.RESTRICT,
    )
    doctor = fields.ForeignKeyField(
        "models.Doctor",
        related_name="medical_records",
        on_delete=fields.RESTRICT,
    )
    diagnosis = fields.TextField(null=False)
    treatment = fields.TextField(null=False)
    notes = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "medical_records"
        ordering = ["-created_at"]
        indexes = (
            ("patient_id",),
            ("doctor_id",),
            ("created_at",),
        )

    def __str__(self) -> str:
        return (
            f"MedicalRecord {self.id} for Patient {self.patient_id} "
            f"by Doctor {self.doctor_id}"
        )

    def __repr__(self) -> str:
        return f"<MedicalRecord id={self.id} patient_id={self.patient_id} doctor_id={self.doctor_id}>"
    
    