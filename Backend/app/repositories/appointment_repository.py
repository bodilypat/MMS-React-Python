# Medical Management System
# Database access and SQL operations 
# backend/app/repositories/appointment_repositories.py 

from datetime import datetime
from typing import Any, Optional

from sqlalchemy import select  # type: ignore[import-not-found]
from sqlalchemy.orm import Session  # type: ignore[import-not-found]

from ..models.appointment import Appointment

class AppointmentRepository:
	"""SQLAlchemy database operations for medical appointments."""

	def __init__(self, db: Session) -> None:
		self.db = db

	def get_by_id(self, appointment_id: int) -> Optional[Appointment]:
		return self.db.get(Appointment, appointment_id)

	def get_all(self, skip: int = 0, limit: int = 100) -> list[Appointment]:
		query = select(Appointment).offset(max(0, skip)).limit(max(0, limit))
		return list(self.db.scalars(query).all())

	def list_for_patient(
		self, patient_id: int, skip: int = 0, limit: int = 100
	) -> list[Appointment]:
		query = (
			select(Appointment)
			.where(Appointment.patient_id == patient_id)
			.order_by(Appointment.appointment_date)
			.offset(max(0, skip))
			.limit(max(0, limit))
		)
		return list(self.db.scalars(query).all())

	def list_for_doctor(
		self, doctor_id: int, skip: int = 0, limit: int = 100
	) -> list[Appointment]:
		query = (
			select(Appointment)
			.where(Appointment.doctor_id == doctor_id)
			.order_by(Appointment.appointment_date)
			.offset(max(0, skip))
			.limit(max(0, limit))
		)
		return list(self.db.scalars(query).all())

	def list_between(
		self, start: datetime, end: datetime, skip: int = 0, limit: int = 100
	) -> list[Appointment]:
		query = (
			select(Appointment)
			.where(
				Appointment.appointment_date >= start,
				Appointment.appointment_date <= end,
			)
			.order_by(Appointment.appointment_date)
			.offset(max(0, skip))
			.limit(max(0, limit))
		)
		return list(self.db.scalars(query).all())

	def create(self, data: dict[str, Any]) -> Appointment:
		appointment = Appointment(**data)
		self.db.add(appointment)
		self.db.commit()
		self.db.refresh(appointment)
		return appointment

	def update(
		self, appointment_id: int, data: dict[str, Any]
	) -> Optional[Appointment]:
		appointment = self.get_by_id(appointment_id)
		if appointment is None:
			return None

		for field, value in data.items():
			if field != "id" and hasattr(appointment, field):
				setattr(appointment, field, value)

		self.db.commit()
		self.db.refresh(appointment)
		return appointment

	def delete(self, appointment_id: int) -> bool:
		appointment = self.get_by_id(appointment_id)
		if appointment is None:
			return False
		self.db.delete(appointment)
		self.db.commit()
		return True
