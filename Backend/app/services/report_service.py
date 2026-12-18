# File: app/services/report_service.py

from datetime import date, datetime, timezone

from fastapi import HTTPException, status  # pyright: ignore[reportMissingImports]

from ..repositories.report_repository import ReportRepository

class ReportService:
    ALLOWED_REPORTS = (
        "dashboard",
        "patients",
        "appointments",
        "billing",
        "laboratory",
        "pharmacy",
    )

    @staticmethod
    def _validate_date_range(
        start_date: date | None,
        end_date: date | None,
    ) -> None:
        if start_date is not None and end_date is not None:
            if start_date > end_date:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Start date cannot be after end date",
                )

    @staticmethod
    def _validate_report(report: str) -> None:
        if not isinstance(report, str) or report not in ReportService.ALLOWED_REPORTS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid report type",
            )

    # -----------------------
    #     Dashboard Report
    # -----------------------
    @staticmethod
    async def dashboard_report(
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        return await ReportRepository.get_dashboard_report(
            start_date=start_date,
            end_date=end_date,
        )

    # -----------------------
    #      Patient Report
    # -----------------------
    @staticmethod
    async def patient_report(
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        return await ReportRepository.get_patient_report(
            start_date=start_date,
            end_date=end_date,
        )

    # ------------------------------
    #       Appointment Report
    # ------------------------------
    @staticmethod
    async def appointment_report(
        start_date: date | None = None,
        end_date: date | None = None,
        doctor_id: str | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        if doctor_id is not None:
            doctor_id = doctor_id.strip()
            if not doctor_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Doctor ID cannot be empty",
                )
        return await ReportRepository.get_appointment_report(
            start_date=start_date,
            end_date=end_date,
            doctor_id=doctor_id,
        )

    # ----------------------------
    #        Billing Report
    # ----------------------------
    @staticmethod
    async def billing_report(
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        return await ReportRepository.get_billing_report(
            start_date=start_date,
            end_date=end_date,
        )

    # ----------------------------
    #       Laboratory Report
    # ----------------------------
    @staticmethod
    async def laboratory_report(
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        return await ReportRepository.get_laboratory_report(
            start_date=start_date,
            end_date=end_date,
        )

    # ---------------------------
    #       Pharmacy Report
    # ---------------------------
    @staticmethod
    async def pharmacy_report(
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_date_range(start_date, end_date)
        return await ReportRepository.get_pharmacy_report(
            start_date=start_date,
            end_date=end_date,
        )

    # ---------------------------
    #       Export PDF
    # ---------------------------
    @staticmethod
    async def export_pdf(
        report: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_report(report)
        ReportService._validate_date_range(start_date, end_date)
        file_path = await ReportRepository.generate_pdf(
            report=report,
            start_date=start_date,
            end_date=end_date,
        )
        return {
            "file_name": f"{report}_report.pdf",
            "file_type": "pdf",
            "download_url": file_path,
            "generated_at": datetime.now(timezone.utc),
        }

    # ----------------------
    #      Export Excel
    # ----------------------
    @staticmethod
    async def export_excel(
        report: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_report(report)
        ReportService._validate_date_range(start_date, end_date)
        file_path = await ReportRepository.generate_excel(
            report=report,
            start_date=start_date,
            end_date=end_date,
        )
        return {
            "file_name": f"{report}_report.xlsx",
            "file_type": "excel",
            "download_url": file_path,
            "generated_at": datetime.now(timezone.utc),
        }

    # -----------------------
    #       Export CSV
    # -----------------------
    @staticmethod
    async def export_csv(
        report: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        ReportService._validate_report(report)
        ReportService._validate_date_range(start_date, end_date)
        file_path = await ReportRepository.generate_csv(
            report=report,
            start_date=start_date,
            end_date=end_date,
        )
        return {
            "file_name": f"{report}_report.csv",
            "file_type": "csv",
            "download_url": file_path,
            "generated_at": datetime.now(timezone.utc),
        }