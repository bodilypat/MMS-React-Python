# Medical Management System
# REST API endpoint
# app/api/v1/endpoints/patients.py

from fastapi import APIRouter, HTTPException, Depends, status  # type: ignore
from sqlalchemy.orm import Session  # type: ignore
from typing import List

from app.api.deps import require_role  # type: ignore
from app.core.database import get_db  # type: ignore
from app.models.user import User  # type: ignore
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate  # type: ignore
from app.services.patient_service import PatientService  # type: ignore

router = APIRouter()

# Create Patient (Admin / Staff)
@router.post(
    "/",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_patient(
    patient_in: PatientCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(["admin", "staff"])),
) -> PatientResponse:
    patient_service = PatientService(db)
    return patient_service.create_patient(patient_in)

# Get All Patients (Admin / Staff / Doctor)
@router.get("/", response_model=List[PatientResponse])
def get_patients(
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_role(["admin", "staff", "doctor"])),
) -> List[PatientResponse]:
    # Referencing the dependency result keeps the authorization dependency active
    # while avoiding an unused-variable warning.
    _ = _current_user
    patient_service = PatientService(db)
    return patient_service.get_patients()

# Get Patient by ID (Admin / Staff / Doctor)
@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_role(["admin", "staff", "doctor"])),
) -> PatientResponse:
    # Referencing the dependency result keeps the authorization dependency active
    # while avoiding an unused-variable warning.
    _ = _current_user
    patient_service = PatientService(db)
    patient = patient_service.get_patient(patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient

# Update Patient (Admin / Staff)
@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int,
    patient_in: PatientUpdate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_role(["admin", "staff"])),
) -> PatientResponse:
    # Referencing the dependency result keeps the authorization dependency active
    # while avoiding an unused-variable warning.
    _ = _current_user
    patient_service = PatientService(db)
    patient = patient_service.update_patient(patient_id, patient_in)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient

# Delete Patient (Admin)
@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_role(["admin"])),
) -> None:
    # Referencing the dependency result keeps the authorization dependency active
    # while avoiding an unused-variable warning.
    _ = _current_user
    patient_service = PatientService(db)
    if not patient_service.delete_patient(patient_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")

