# Medical Management System 
# REST API endpoints 
# backend/app/api/v1/endpoints/billing.py

"""Billing API endpoints."""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.billing import Billing

router = APIRouter(prefix="/billing", tags=["Billing"])


class BillingStatus(str, Enum):
	PENDING = "pending"
	PAID = "paid"
	OVERDUE = "overdue"
	CANCELLED = "cancelled"


class BillingCreate(BaseModel):
	patient_id: int = Field(gt=0)
	amount: Decimal = Field(gt=0, decimal_places=2)
	description: str = Field(min_length=1, max_length=500)
	due_date: date
	status: BillingStatus = BillingStatus.PENDING


class BillingUpdate(BaseModel):
	amount: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
	description: Optional[str] = Field(default=None, min_length=1, max_length=500)
	due_date: Optional[date] = None
	status: Optional[BillingStatus] = None


class BillingResponse(BaseModel):
	id: int
	patient_id: int
	amount: Decimal
	description: str
	due_date: date
	status: BillingStatus
	created_at: datetime

	model_config = ConfigDict(from_attributes=True)


@router.post("", response_model=BillingResponse, status_code=status.HTTP_201_CREATED)
def create_billing(payload: BillingCreate, db: Session = Depends(get_db)):
	"""Create a billing record."""
	record = Billing(**payload.model_dump())
	db.add(record)
	db.commit()
	db.refresh(record)
	return record


@router.get("", response_model=list[BillingResponse])
def list_billing(
	patient_id: Optional[int] = Query(default=None, gt=0),
	billing_status: Optional[BillingStatus] = Query(default=None, alias="status"),
	skip: int = Query(default=0, ge=0),
	limit: int = Query(default=100, ge=1, le=500),
	db: Session = Depends(get_db),
):
	"""List billing records, optionally filtered by patient and status."""
	query = db.query(Billing)
	if patient_id is not None:
		query = query.filter(Billing.patient_id == patient_id)
	if billing_status is not None:
		query = query.filter(Billing.status == billing_status.value)
	return query.order_by(Billing.id.desc()).offset(skip).limit(limit).all()


@router.get("/{billing_id}", response_model=BillingResponse)
def get_billing(billing_id: int, db: Session = Depends(get_db)):
	"""Get a billing record by ID."""
	record = db.query(Billing).filter(Billing.id == billing_id).first()
	if record is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Billing record not found")
	return record


@router.patch("/{billing_id}", response_model=BillingResponse)
def update_billing(
	billing_id: int,
	payload: BillingUpdate,
	db: Session = Depends(get_db),
):
	"""Update supplied fields on a billing record."""
	record = db.query(Billing).filter(Billing.id == billing_id).first()
	if record is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Billing record not found")

	for field, value in payload.model_dump(exclude_unset=True).items():
		setattr(record, field, value.value if isinstance(value, BillingStatus) else value)
	db.commit()
	db.refresh(record)
	return record


@router.delete("/{billing_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_billing(billing_id: int, db: Session = Depends(get_db)):
	"""Delete a billing record."""
	record = db.query(Billing).filter(Billing.id == billing_id).first()
	if record is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Billing record not found")
	db.delete(record)
	db.commit()
