# ************************************************************
# File: app/repositories/doctor_repository.py
# ************************************************************

from uuid import UUID

from sqlalchemy import or_

from sqlalchemy.orm import Session

from ..models.doctor import Doctor
from ..models.appointment import Appointment
from ..models.patient import Patient

from ..schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
)

class DoctorRepository:
    """
    Database access layer for Doctor entity.

    Service
       |
       v
    Repository
       |
       v
    SQLAlchemy
    """

    # ---------------------------
    # Helpers
    # ---------------------------
    @staticmethod
    def _commit(
        db: Session,
        instance=None,
    ):
        try:
            db.commit()
            if instance:
                db.refresh(instance)
        except Exception:
            db.rollback()
            raise

    # --------------------------
    # Get By ID
    # --------------------------
    @staticmethod
    def get_by_id(
        db: Session,
        doctor_id: UUID,
    ) -> Doctor | None:
        return (
            db.query(Doctor)
            .filter(
                Doctor.doctor_id == doctor_id
            )
            .first()
        )

    # --------------------------
    # Create
    # --------------------------
    @staticmethod
    def create(
        db: Session,
        payload: DoctorCreate,
    ) -> Doctor:
        doctor = Doctor(
            **payload.model_dump()
        )
        db.add(doctor)
        DoctorRepository._commit(
            db,
            doctor,
        )
        return doctor

    # -----------------------------------
    # List + Filtering + Pagination
    # -----------------------------------
    @staticmethod
    def get_all(
        db: Session,
        *,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
        specialization: str | None = None,
        department: str | None = None,
        status: str | None = None,
        available: bool | None = None,
    ):

        query = db.query(
            Doctor
        )
        if search:

            query = query.filter(
                or_(
                    Doctor.first_name.ilike(
                        f"%{search}%"
                    ),
                    Doctor.last_name.ilike(
                        f"%{search}%"
                    ),
                    Doctor.email.ilike(
                        f"%{search}%"
                    ),
                    Doctor.phone.ilike(
                        f"%{search}%"
                    ),
                )
            )
        if specialization:
            query = query.filter(
                Doctor.specialization ==
                specialization
            )
        if department:
            query = query.filter(
                Doctor.department ==
                department
            )
        if status:
            query = query.filter(
                Doctor.status ==
                status
            )
        if available is not None:
            query = query.filter(
                Doctor.is_available ==
                available
            )
        total = query.count()
        items = (
            query
            .order_by(
                Doctor.created_at.desc()
            )
            .offset(
                (page - 1) * size
            )
            .limit(size)
            .all()
        )
        return items, total

    # -----------------------------------
    # Update
    # -----------------------------------
    @staticmethod
    def update(
        db: Session,
        doctor: Doctor,
        payload: DoctorUpdate,
    ) -> Doctor:
        changes = payload.model_dump(
            exclude_unset=True
        )
        for field, value in changes.items():
            setattr(
                doctor,
                field,
                value,
            )
        DoctorRepository._commit(
            db,
            doctor,
        )
        return doctor

    # ---------------------------------
    # Delete
    # ---------------------------------
    @staticmethod
    def delete(
        db: Session,
        doctor: Doctor,
    ) -> None:
        db.delete(
            doctor
        )
        DoctorRepository._commit(
            db
        )

    # ---------------------------------
    # Search
    # ---------------------------------
    @staticmethod
    def search(
        db: Session,
        keyword: str,
    ):
        return (
            db.query(Doctor)
            .filter(
                or_(
                    Doctor.first_name.ilike(
                        f"%{keyword}%"
                    ),
                    Doctor.last_name.ilike(
                        f"%{keyword}%"
                    ),
                    Doctor.specialization.ilike(
                        f"%{keyword}%"
                    ),
                )
            )
            .all()
        )

    # ----------------------------
    # Status
    # ----------------------------
    @staticmethod
    def update_status(
        db: Session,
        doctor: Doctor,
        status: str,
    ) -> Doctor:
        doctor.status = status
        DoctorRepository._commit(
            db,
            doctor,
        )
        return doctor

    # ----------------------------
    # Availability
    # ----------------------------
    @staticmethod
    def update_availability(
        db: Session,
        doctor: Doctor,
        available: bool,
    ) -> Doctor:
        
        doctor.is_available = available
        DoctorRepository._commit(
            db,
            doctor,
        )
        return doctor

    # ----------------------------
    # Schedule
    # ----------------------------
    @staticmethod
    def get_schedule(
        _db: Session,
        doctor: Doctor,
    ):
        del _db
        return doctor.schedule
    @staticmethod
    def update_schedule(
        db: Session,
        doctor: Doctor,
        schedule: dict,
    ) -> Doctor:
        doctor.schedule = schedule

        DoctorRepository._commit(
            db,
            doctor,
        )
        return doctor

    # -----------------------------
    # Appointments
    # -----------------------------
    @staticmethod
    def get_appointments(
        db: Session,
        doctor_id: UUID,
        page: int = 1,
        size: int = 10,
    ):
        return (
            db.query(Appointment)
            .filter(
                Appointment.doctor_id ==
                doctor_id
            )
            .order_by(
                Appointment.date.desc()
            )
            .offset(
                (page - 1) * size
            )
            .limit(size)
            .all()
        )

    # --------------------------------
    # Patients
    # --------------------------------
    @staticmethod
    def get_patients(
        db: Session,
        doctor_id: UUID,
        page: int = 1,
        size: int = 10,
    ):
        return (
            db.query(
                Patient
            )
            .join(
                Appointment,
                Appointment.patient_id ==
                Patient.patient_id,
            )
            .filter(
                Appointment.doctor_id ==
                doctor_id
            )
            .distinct()
            .offset(
                (page - 1) * size
            )
            .limit(size)
            .all()
        )

    # --------------------------------
    # Statistics
    # --------------------------------
    @staticmethod
    def count_appointments(
        db: Session,
        doctor_id: UUID,
    ) -> int:
        return (
            db.query(
                Appointment
            )
            .filter(
                Appointment.doctor_id ==
                doctor_id
            )
            .count()
        )

    @staticmethod
    def count_patients(
        db: Session,
        doctor_id: UUID,
    ) -> int:
        return (
            db.query(
                Patient
            )
            .join(
                Appointment
            )
            .filter(
                Appointment.doctor_id ==
                doctor_id
            )
            .distinct()
            .count()
        )
