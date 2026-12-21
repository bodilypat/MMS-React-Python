# ***************************************************
# File: app/repositories/patient_repository.py
# ***************************************************

from typing import Optional, Tuple, List

try:
    from sqlalchemy import case, func, or_  # type: ignore[import-not-found]
    from sqlalchemy.orm import Session  # type: ignore[import-not-found]
except ImportError:
    # SQLAlchemy is a runtime dependency and should be installed from requirements.txt.
    raise ImportError("SQLAlchemy is required. Install the Backend dependencies before running the application.")

from ..models.patient import Patient

class PatientRepository:
    """
    Patient database repository.

    Handles:
    - CRUD operations
    - Filtering
    - Searching
    - Pagination
    - Statistics
    """
    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    # ------------------------
    #          CREATE
    # ------------------------
    def create(
        self,
        patient_data,
    ) -> Patient:
        patient = Patient(
            **patient_data.model_dump()
        )

        self.db.add(patient)
        self.db.commit()
        self.db.refresh(patient)

        return patient

    # ------------------------
    #        GET BY ID
    # ------------------------
    def get_by_id(
        self,
        patient_id: int,
    ) -> Optional[Patient]:
        return (
            self.db
            .query(Patient)
            .filter(
                Patient.id == patient_id
            )
            .first()
        )

    # ------------------------
    #       GET BY EMAIL
    # ------------------------
    def get_by_email(
        self,
        email: str,
    ) -> Optional[Patient]:
        return (
            self.db
            .query(Patient)
            .filter(
                Patient.email == email
            )
            .first()
        )

    # ------------------------
    # GET ALL PATIENTS
    # Pagination + Filters
    # ------------------------
    def get_all(
        self,
        search: Optional[str] = None,
        gender: Optional[str] = None,
        blood_group: Optional[str] = None,
        page: int = 1,
        limit: int = 10,
    ) -> Tuple[List[Patient], int]:
        query = (
            self.db
            .query(Patient)
        )

        # -----------------------------
        # Search
        # -----------------------------
        if search:
            keyword = (
                f"%{search}%"
            )
            query = query.filter(
                or_(
                    Patient.first_name.ilike(keyword),
                    Patient.last_name.ilike(keyword),
                    Patient.email.ilike(keyword),
                    Patient.phone.ilike(keyword),
                )
            )

        # -----------------------------
        # Gender filter
        # -----------------------------
        if gender:
            query = query.filter(
                Patient.gender == gender
            )

        # -----------------------------
        # Blood group filter
        # -----------------------------
        if blood_group:
            query = query.filter(
                Patient.blood_group ==
                blood_group
            )

        # -----------------------------
        # Total count
        # -----------------------------
        total = query.with_entities(
            func.count(Patient.id)
        ).scalar() or 0

        # -----------------------------
        # Pagination
        # -----------------------------
        patients = (
            query
            .offset(
                (page - 1) * limit
            )
            .limit(limit)
            .all()
        )
        return patients, total

    # --------------------------------
    #             UPDATE
    # --------------------------------
    def update(
        self,
        patient: Patient,
        update_data: dict,
    ) -> Patient:
        for field, value in update_data.items():
            setattr(
                patient,
                field,
                value
            )
        self.db.commit()
        self.db.refresh(patient)

        return patient

    # -------------------------
    #         DELETE
    # -------------------------
    def delete(
        self,
        patient: Patient,
    ) -> None:
        self.db.delete(patient)
        self.db.commit()

    # -------------------------
    #        SEARCH
    # -------------------------
    def search(
        self,
        keyword: str,
    ) -> List[Patient]:
        search_term = (
            f"%{keyword}%"
        )
        return (
            self.db
            .query(Patient)
            .filter(
                or_(
                    Patient.first_name.ilike(
                        search_term
                    ),

                    Patient.last_name.ilike(
                        search_term
                    ),

                    Patient.email.ilike(
                        search_term
                    ),

                    Patient.phone.ilike(
                        search_term
                    ),
                )
            )
            .all()
        )

    # --------------------------
    #        STATISTICS
    # --------------------------
    def statistics(
        self,
    ):
        total_patients, male_patients, female_patients = (
            self.db
            .query(
                func.count(
                    Patient.id
                ),
                func.sum(
                    case((Patient.gender == "Male", 1), else_=0)
                ),
                func.sum(
                    case((Patient.gender == "Female", 1), else_=0)
                ),
            )
            .one()

        blood_groups = (
            self.db
            .query(
                Patient.blood_group,
                func.count(
                    Patient.id
                )
            )
            .group_by(
                Patient.blood_group
            )
            .all()
        )

        return {

            "total_patients":
                total_patients or 0,

            "male_patients":
                male_patients or 0,

            "female_patients":
                female_patients or 0,

            "blood_group_distribution": {
                group: count
                for group, count
                in blood_groups
                if group
            },

        }
