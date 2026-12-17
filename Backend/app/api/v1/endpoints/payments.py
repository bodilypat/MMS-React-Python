# Medical Management System
# REST API endpoints
# backend/app/api/v1/endpoints/payments.py

from datetime import datetime
from typing import List, Optional, Protocol
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query, Request, status
from pydantic import BaseModel, Field


router = APIRouter(prefix="/payments", tags=["payments"])


class PaymentCreate(BaseModel):
	patient_id: UUID
	amount_minor: int = Field(..., gt=0, description="Amount in the currency's smallest unit")
	currency: str = Field(..., min_length=3, max_length=3, regex="^[A-Za-z]{3}$")
	payment_method_token: str = Field(
		..., min_length=1, max_length=512,
		description="Payment-provider token; do not submit raw card details.",
	)


class PaymentResponse(BaseModel):
	id: UUID
	patient_id: UUID
	amount_minor: int
	currency: str
	status: str
	created_at: datetime

	class Config:
		orm_mode = True


class PaymentService(Protocol):
	async def create(self, data: PaymentCreate, idempotency_key: str): ...
	async def list_for_patient(self, patient_id: UUID, limit: int, offset: int) -> List[PaymentResponse]: ...
	async def get(self, payment_id: UUID) -> Optional[PaymentResponse]: ...
	async def cancel(self, payment_id: UUID) -> Optional[PaymentResponse]: ...


def _service(request: Request) -> PaymentService:
	service = getattr(request.app.state, "payment_service", None)
	if service is None:
		raise HTTPException(
			status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
			detail="Payment service is not configured",
		)
	return service


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
	data: PaymentCreate,
	request: Request,
	idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=1, max_length=255),
):
	"""Create a payment; the service handles provider integration and persistence."""
	return await _service(request).create(data, idempotency_key)


@router.get("", response_model=List[PaymentResponse])
async def list_payments(
	patient_id: UUID,
	request: Request,
	limit: int = Query(50, ge=1, le=100),
	offset: int = Query(0, ge=0),
):
	return await _service(request).list_for_patient(patient_id, limit, offset)


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: UUID, request: Request):
	payment = await _service(request).get(payment_id)
	if payment is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
	return payment


@router.post("/{payment_id}/cancel", response_model=PaymentResponse)
async def cancel_payment(payment_id: UUID, request: Request):
	payment = await _service(request).cancel(payment_id)
	if payment is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
	return payment