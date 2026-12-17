# Medical Management System 
# REST API endpoints
# backend/app/api/v1/emdpoints/pharmacy.py

"""REST endpoints for managing pharmacy inventory records."""

# Imports are resolved from the Backend environment; suppress Pylance false negatives
# when that environment is not selected in the editor.
# pyright: ignore[reportMissingImports]

from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status  # pyright: ignore[reportMissingImports]
from fastapi.encoders import jsonable_encoder  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import Session  # pyright: ignore[reportMissingImports]

from app.api.deps import get_db  # pyright: ignore[reportMissingImports]
from app.models.pharmacy import Pharmacy  # pyright: ignore[reportMissingImports]

router = APIRouter(prefix="/pharmacy", tags=["pharmacy"])


def _writable_fields() -> set[str]:
	"""Return mapped fields, excluding generated primary-key columns."""
	return {
		column.name
		for column in Pharmacy.__table__.columns
		if not column.primary_key and not column.computed
	}


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_pharmacy_record(
	payload: dict[str, Any] = Body(...), db: Session = Depends(get_db)
) -> Any:
	fields = _writable_fields()
	values = {key: value for key, value in payload.items() if key in fields}
	if not values:
		raise HTTPException(status_code=400, detail="No valid pharmacy fields supplied")

	record = Pharmacy(**values)
	db.add(record)
	db.commit()
	db.refresh(record)
	return jsonable_encoder(record)


@router.get("/")
def list_pharmacy_records(
	skip: int = Query(0, ge=0),
	limit: int = Query(100, ge=1, le=500),
	db: Session = Depends(get_db),
) -> Any:
	records = db.query(Pharmacy).offset(skip).limit(limit).all()
	return jsonable_encoder(records)


@router.get("/{record_id}")
def get_pharmacy_record(record_id: int, db: Session = Depends(get_db)) -> Any:
	record = db.query(Pharmacy).filter(Pharmacy.id == record_id).first()
	if record is None:
		raise HTTPException(status_code=404, detail="Pharmacy record not found")
	return jsonable_encoder(record)


@router.put("/{record_id}")
def update_pharmacy_record(
	record_id: int,
	payload: dict[str, Any] = Body(...),
	db: Session = Depends(get_db),
) -> Any:
	record = db.query(Pharmacy).filter(Pharmacy.id == record_id).first()
	if record is None:
		raise HTTPException(status_code=404, detail="Pharmacy record not found")

	fields = _writable_fields()
	for key, value in payload.items():
		if key in fields:
			setattr(record, key, value)
	db.commit()
	db.refresh(record)
	return jsonable_encoder(record)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pharmacy_record(record_id: int, db: Session = Depends(get_db)) -> None:
	record = db.query(Pharmacy).filter(Pharmacy.id == record_id).first()
	if record is None:
		raise HTTPException(status_code=404, detail="Pharmacy record not found")
	db.delete(record)
	db.commit()
