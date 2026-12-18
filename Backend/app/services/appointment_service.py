# Medical Management System
# Business logic and application rules
# backend/app/services/appointment_service.py

from datetime import datetime
from typing import Any, Mapping, Optional


class AppointmentService:
	"""Appointment operations and rules, backed by a SQLAlchemy-style session."""

	ACTIVE_STATUSES = {"scheduled", "confirmed"}
	ALLOWED_STATUSES = ACTIVE_STATUSES | {"cancelled", "completed"}
	EDITABLE_FIELDS = {"patient_id", "doctor_id", "appointment_date", "status", "notes"}

	def __init__(self, db: Any, appointment_model: Any) -> None:
		self.db = db
		self.appointment_model = appointment_model

	def create_appointment(self, data: Mapping[str, Any]) -> Any:
		values = dict(data)
		self._validate_required(values)
		values.setdefault("status", "scheduled")
		self._validate_status(values["status"])
		self._validate_date(values["appointment_date"])
		self._ensure_slot_available(
			values["doctor_id"], values["appointment_date"]
		)

		appointment = self.appointment_model(**values)
		try:
			self.db.add(appointment)
			self.db.commit()
			self.db.refresh(appointment)
			return appointment
		except Exception:
			self.db.rollback()
			raise

	def get_appointment(self, appointment_id: Any) -> Any:
		appointment = self.db.query(self.appointment_model).get(appointment_id)
		if appointment is None:
			raise LookupError("Appointment not found")
		return appointment

	def list_appointments(
		self,
		patient_id: Optional[Any] = None,
		doctor_id: Optional[Any] = None,
		status: Optional[str] = None,
	) -> list[Any]:
		query = self.db.query(self.appointment_model)
		if patient_id is not None:
			query = query.filter(self.appointment_model.patient_id == patient_id)
		if doctor_id is not None:
			query = query.filter(self.appointment_model.doctor_id == doctor_id)
		if status is not None:
			self._validate_status(status)
			query = query.filter(self.appointment_model.status == status)
		return query.all()

	def update_appointment(self, appointment_id: Any, changes: Mapping[str, Any]) -> Any:
		appointment = self.get_appointment(appointment_id)
		values = dict(changes)
		unknown = values.keys() - self.EDITABLE_FIELDS
		if unknown:
			raise ValueError(f"Unsupported appointment fields: {', '.join(sorted(unknown))}")

		if "status" in values:
			self._validate_status(values["status"])
		if "appointment_date" in values:
			self._validate_date(values["appointment_date"])

		doctor_id = values.get("doctor_id", appointment.doctor_id)
		appointment_date = values.get("appointment_date", appointment.appointment_date)
		if (
			doctor_id != appointment.doctor_id
			or appointment_date != appointment.appointment_date
		):
			self._ensure_slot_available(
				doctor_id, appointment_date, exclude_id=appointment_id
			)

		try:
			for field, value in values.items():
				setattr(appointment, field, value)
			self.db.commit()
			self.db.refresh(appointment)
			return appointment
		except Exception:
			self.db.rollback()
			raise

	def cancel_appointment(self, appointment_id: Any) -> Any:
		appointment = self.get_appointment(appointment_id)
		if appointment.status in {"completed", "cancelled"}:
			raise ValueError(f"Cannot cancel an appointment with status '{appointment.status}'")
		return self.update_appointment(appointment_id, {"status": "cancelled"})

	def delete_appointment(self, appointment_id: Any) -> None:
		appointment = self.get_appointment(appointment_id)
		try:
			self.db.delete(appointment)
			self.db.commit()
		except Exception:
			self.db.rollback()
			raise

	@staticmethod
	def _validate_required(data: Mapping[str, Any]) -> None:
		for field in ("patient_id", "doctor_id", "appointment_date"):
			if data.get(field) is None:
				raise ValueError(f"'{field}' is required")

	@staticmethod
	def _validate_date(value: Any) -> None:
		if not isinstance(value, datetime):
			raise ValueError("appointment_date must be a datetime")

	@classmethod
	def _validate_status(cls, status: str) -> None:
		if status not in cls.ALLOWED_STATUSES:
			raise ValueError(f"Invalid appointment status: {status}")

	def _ensure_slot_available(
		self, doctor_id: Any, appointment_date: datetime, exclude_id: Any = None
	) -> None:
		query = self.db.query(self.appointment_model).filter(
			self.appointment_model.doctor_id == doctor_id,
			self.appointment_model.appointment_date == appointment_date,
			self.appointment_model.status.in_(self.ACTIVE_STATUSES),
		)
		if exclude_id is not None:
			query = query.filter(self.appointment_model.id != exclude_id)
		if query.first() is not None:
			raise ValueError("The doctor already has an appointment at this time")


