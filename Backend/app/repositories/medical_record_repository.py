# ********************************************************
# File: app/repositories/medical_history_repository.py
# ********************************************************

from typing import Optional, List
from sqlalchemy.orm import Session  # pyright: ignore[reportMissingImports]

from sqlalchemy import (  # pyright: ignore[reportMissingImports]
    or_,
    desc,
)

from app.models.medical_history import (
    MedicalHistory,
)

class MedicalHistoryRepository:
    """
    Medical History database repository.

    Handles:
    - CRUD operations
    - Patient history queries
    - Searching
    - Latest record retrieval
    """
    def __init__(
        self,
        db: Session,
    ):

        self.db = db

    # --------------------------
    # CREATE MEDICAL HISTORY
    # --------------------------
    def create(
        self,
        data,
    ) -> MedicalHistory:
        history = MedicalHistory(
            **data.model_dump()
        )
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history

    # --------------------------
    # GET BY ID
    # --------------------------
    def get_by_id(
        self,
        history_id: int,
    ) -> Optional[MedicalHistory]:
        return (
            self.db
            .query(MedicalHistory)
            .filter(
                MedicalHistory.id == history_id
            )
            .first()
        )

    # ------------------------------
    # GET ALL HISTORY FOR PATIENT
    # ------------------------------
    def get_by_patient(
        self,
        patient_id: int,
    ) -> List[MedicalHistory]:
        return (
            self.db
            .query(MedicalHistory)
            .filter(
                MedicalHistory.patient_id == patient_id
            )
            .order_by(
                desc(
                    MedicalHistory.visit_date
                )
            )
            .all()
        )

    # ------------------------
    # UPDATE
    # ------------------------
    def update(
        self,
        history: MedicalHistory,
        update_data: dict,
    ) -> MedicalHistory:
        for field, value in update_data.items():

            setattr(
                history,
                field,
                value
            )
        self.db.commit()
        self.db.refresh(history)
        return history

    # ---------------------------
    # DELETE
    # ---------------------------
    def delete(
        self,
        history: MedicalHistory,
    ) -> None:
        self.db.delete(history)
        self.db.commit()

    # ---------------------------
    # SEARCH MEDICAL HISTORY
    # ---------------------------
    def search(
        self,
        patient_id: int,
        keyword: str,
    ) -> List[MedicalHistory]:
        search_term = (
            f"%{keyword}%"
        )
        return (
            self.db
            .query(MedicalHistory)
            .filter(
                MedicalHistory.patient_id
                == patient_id
            )
            .filter(
                or_(
                    MedicalHistory.diagnosis.ilike(
                        search_term
                    ),

                    MedicalHistory.description.ilike(
                        search_term
                    ),

                    MedicalHistory.symptoms.ilike(
                        search_term
                    ),

                    MedicalHistory.treatment.ilike(
                        search_term
                    ),

                    MedicalHistory.medications.ilike(
                        search_term
                    ),
                )
            )
            .order_by(
                desc(
                    MedicalHistory.visit_date
                )
            )
            .all()
        )

    # -------------------------------
    # GET LATEST RECORD
    # -------------------------------
    def get_latest(
        self,
        patient_id: int,
    ) -> Optional[MedicalHistory]:
        return (
            self.db
            .query(MedicalHistory)
            .filter(
                MedicalHistory.patient_id
                == patient_id
            )
            .order_by(
                desc(
                    MedicalHistory.visit_date
                )
            )
            .first()
        )
    
    # -------------------------
    # COUNT PATIENT RECORDS
    # -------------------------
    def count_by_patient(
        self,
        patient_id: int,
    ) -> int:
        return (
            self.db
            .query(MedicalHistory)
            .filter(
                MedicalHistory.patient_id
                == patient_id
            )
            .count()
        )
