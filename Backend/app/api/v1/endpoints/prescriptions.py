# Medical Management System
# REST API endpoint
# app/api/v1/endpoints/prescriptions.py

# The backend environment provides FastAPI, SQLAlchemy, and the app package at runtime.
# pyright: reportMissingImports=false

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ....db.session import get_db
from ....models.prescription import Prescription
from ....schemas.prescription import (
    PrescriptionCreate,
    PrescriptionResponse,
    PrescriptionUpdate,
)

router = APIRouter()


@router.get("/", response_model=list[PrescriptionResponse])
def list_prescriptions(
    skip: int = 0,
    limit: int = 100,
    patient_id: Optional[int] = None,
    doctor_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """Return prescriptions, optionally filtered by patient or doctor."""
    query = db.query(Prescription)
    if patient_id is not None:
        query = query.filter(Prescription.patient_id == patient_id)
    if doctor_id is not None:
        query = query.filter(Prescription.doctor_id == doctor_id)

    return query.offset(skip).limit(limit).all()


@router.get("/{prescription_id}", response_model=PrescriptionResponse)
def get_prescription(prescription_id: int, db: Session = Depends(get_db)):
    """Return a prescription by ID."""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")
    return prescription


@router.post("/", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_prescription(
    prescription: PrescriptionCreate,
    db: Session = Depends(get_db),
):
    """Create a new prescription."""
    db_prescription = Prescription(**prescription.model_dump())
    db.add(db_prescription)
    db.commit()
    db.refresh(db_prescription)
    return db_prescription


@router.put("/{prescription_id}", response_model=PrescriptionResponse)
def replace_prescription(
    prescription_id: int,
    prescription: PrescriptionCreate,
    db: Session = Depends(get_db),
):
    """Replace an existing prescription."""
    db_prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not db_prescription:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")

    for field, value in prescription.model_dump().items():
        setattr(db_prescription, field, value)

    db.commit()
    db.refresh(db_prescription)
    return db_prescription


@router.patch("/{prescription_id}", response_model=PrescriptionResponse)
def update_prescription(
    prescription_id: int,
    prescription: PrescriptionUpdate,
    db: Session = Depends(get_db),
):
    """Partially update an existing prescription."""
    db_prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not db_prescription:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")

    for field, value in prescription.model_dump(exclude_unset=True).items():
        setattr(db_prescription, field, value)

    db.commit()
    db.refresh(db_prescription)
    return db_prescription


@router.delete("/{prescription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prescription(prescription_id: int, db: Session = Depends(get_db)):
    """Delete a prescription."""
    db_prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not db_prescription:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prescription not found")

    db.delete(db_prescription)
    db.commit()
