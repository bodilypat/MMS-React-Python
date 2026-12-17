# Medical Management System
# REST API endpoints
# backend/app/api/v1/endpoints/reports.py

from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(prefix="/reports", tags=["reports"])


def _validate_date_range(start_date: date, end_date: date) -> None:
	if start_date > end_date:
		raise HTTPException(
			status_code=422, detail="start_date must be on or before end_date"
		)


@router.get("/appointments")
def appointment_report(
	start_date: date = Query(..., description="First day to include"),
	end_date: date = Query(..., description="Last day to include"),
	db: Session = Depends(get_db),
) -> dict[str, Any]:
	"""Return appointment totals grouped by status for an inclusive date range."""
	_validate_date_range(start_date, end_date)

	rows = db.execute(
		text(
			"""SELECT status, COUNT(*) AS total
			   FROM appointments
			   WHERE appointment_date >= :start_date
				 AND appointment_date < :end_exclusive
			   GROUP BY status
			   ORDER BY status"""
		),
		{
			"start_date": start_date,
			"end_exclusive": end_date.fromordinal(end_date.toordinal() + 1),
		},
	).mappings().all()

	totals = {str(row["status"]): int(row["total"]) for row in rows}
	return {
		"start_date": start_date,
		"end_date": end_date,
		"total_appointments": sum(totals.values()),
		"by_status": totals,
	}


@router.get("/patients/registrations")
def patient_registration_report(
	start_date: date = Query(..., description="First day to include"),
	end_date: date = Query(..., description="Last day to include"),
	db: Session = Depends(get_db),
) -> dict[str, Any]:
	"""Return the number of patients registered during an inclusive date range."""
	_validate_date_range(start_date, end_date)

	result = db.execute(
		text(
			"""SELECT COUNT(*) AS total
			   FROM patients
			   WHERE created_at >= :start_date
				 AND created_at < :end_exclusive"""
		),
		{
			"start_date": start_date,
			"end_exclusive": end_date.fromordinal(end_date.toordinal() + 1),
		},
	).scalar_one()

	return {
		"start_date": start_date,
		"end_date": end_date,
		"new_patient_registrations": int(result),
	}
