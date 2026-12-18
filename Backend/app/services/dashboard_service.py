#File: app/services/dashboard_service.py

from ..repositories.patient_repository import PatientRepository
from ..repositories.doctor_repository import DoctorRepository  # type: ignore[reportMissingImports]
from ..repositories.appointment_repository import AppointmentRepository  # type: ignore[reportMissingImports]
from ..repositories.prescription_repository import PrescriptionRepository
from ..repositories.billing_repository import BillingRepository
from ..repositories.laboratory_repository import LaboratoryRepository
from ..repositories.notification_repository import NotificationRepository  # type: ignore[reportMissingImports]

import asyncio

class DashboardService:
    """Business rules for dashboard operations."""

    PERIOD_ALIASES = {
        "today": "day",
        "daily": "day",
        "day": "day",
        "weekly": "week",
        "week": "week",
        "monthly": "month",
        "month": "month",
        "yearly": "year",
        "year": "year",
    }

    @staticmethod
    def _validate_positive_id(entity_name: str, entity_id: int) -> None:
        if isinstance(entity_id, bool) or not isinstance(entity_id, int) or entity_id <= 0:
            raise ValueError(f"{entity_name}_id must be a positive integer")

    @staticmethod
    def _normalize_period(period: str) -> str:
        if not isinstance(period, str):
            raise ValueError("period must be one of: day, week, month, year")

        normalized = DashboardService.PERIOD_ALIASES.get(period.strip().lower())
        if normalized is None:
            raise ValueError("period must be one of: day, week, month, year")
        return normalized

    @staticmethod
    def _normalize_limit(limit: int) -> int:
        if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
            raise ValueError("limit must be a positive integer")
        return min(limit, 100)

    @staticmethod
    async def get_summary(db):
        """Dashboard summary cards, loaded concurrently."""
        values = await asyncio.gather(
            PatientRepository.count(db),
            DoctorRepository.count(db),
            AppointmentRepository.count(db),
            PrescriptionRepository.count(db),
            BillingRepository.total_revenue(db),
            LaboratoryRepository.count(db),
            NotificationRepository.count(db),
        )

        keys = (
            "total_patients", "total_doctors", "total_appointments",
            "total_prescriptions", "total_revenue", "total_lab_tests",
            "total_notifications",
        )
        return dict(zip(keys, values))

    @staticmethod
    async def get_statistics(db):
        """Dashboard statistics, loaded concurrently."""
        values = await asyncio.gather(
            PatientRepository.today_count(db),
            AppointmentRepository.today_count(db),
            AppointmentRepository.completed_count(db),
            AppointmentRepository.pending_count(db),
            AppointmentRepository.cancelled_count(db),
            DoctorRepository.active_count(db),
            LaboratoryRepository.pending_count(db),
            LaboratoryRepository.completed_count(db),
            BillingRepository.unpaid_count(db),
            BillingRepository.monthly_revenue(db),
        )

        keys = (
            "today_patients", "today_appointments", "completed_appointments",
            "pending_appointments", "cancelled_appointments", "active_doctors",
            "pending_lab_tests", "completed_lab_tests", "unpaid_bills",
            "monthly_revenue",
        )
        return dict(zip(keys, values))

    @staticmethod
    async def get_chart_data(db, period: str):
        """Dashboard chart data for a validated reporting period."""
        period = DashboardService._normalize_period(period)

        appointments, patients, revenue = await asyncio.gather(
            AppointmentRepository.chart_data(db, period),
            PatientRepository.chart_data(db, period),
            BillingRepository.chart_data(db, period),
        )

        return {
            "period": period,
            "appointments": appointments,
            "patients": patients,
            "revenue": revenue,
        }

    @staticmethod
    async def get_recent_activities(db, limit: int):
        """Recent system activities, limited to prevent oversized responses."""
        limit = DashboardService._normalize_limit(limit)
        activities = await NotificationRepository.recent_activities(db, limit)
        if activities is None:
            activities = []

        return {"total": len(activities), "activities": activities}

    @staticmethod
    async def get_admin_dashboard(db):
        """Administrator dashboard aggregates."""
        summary, statistics, recent = await asyncio.gather(
            DashboardService.get_summary(db),
            DashboardService.get_statistics(db),
            DashboardService.get_recent_activities(db, 10),
        )

        return {
            "summary": summary,
            "statistics": statistics,
            "recent_activities": recent["activities"],
        }

    @staticmethod
    async def get_doctor_dashboard(db, doctor_id: int):
        """Doctor-scoped dashboard; all access is restricted to the given doctor."""
        DashboardService._validate_positive_id("doctor", doctor_id)

        today, upcoming, completed, patients, prescriptions, lab_results = await asyncio.gather(
            AppointmentRepository.today_by_doctor(db, doctor_id),
            AppointmentRepository.upcoming_by_doctor(db, doctor_id),
            AppointmentRepository.completed_by_doctor(db, doctor_id),
            PatientRepository.total_by_doctor(db, doctor_id),
            PrescriptionRepository.pending_by_doctor(db, doctor_id),
            LaboratoryRepository.pending_by_doctor(db, doctor_id),
        )

        return {
            "today_appointments": today,
            "upcoming_appointments": upcoming,
            "completed_appointments": completed,
            "total_patients": patients,
            "pending_prescriptions": prescriptions,
            "pending_lab_results": lab_results,
        }

    @staticmethod
    async def get_patient_dashboard(db, patient_id: int):
        """Patient-scoped dashboard; all access is restricted to the given patient."""
        DashboardService._validate_positive_id("patient", patient_id)

        next_date, appointments, prescriptions, lab_results, unpaid_bills, notifications = await asyncio.gather(
            AppointmentRepository.next_for_patient(db, patient_id),
            AppointmentRepository.total_for_patient(db, patient_id),
            PrescriptionRepository.total_for_patient(db, patient_id),
            LaboratoryRepository.pending_for_patient(db, patient_id),
            BillingRepository.unpaid_for_patient(db, patient_id),
            NotificationRepository.unread_count(db, patient_id),
        )

        return {
            "next_appointment_date": next_date,
            "total_appointments": appointments,
            "total_prescriptions": prescriptions,
            "pending_lab_results": lab_results,
            "unpaid_bills": unpaid_bills,
            "notifications": notifications,
        }