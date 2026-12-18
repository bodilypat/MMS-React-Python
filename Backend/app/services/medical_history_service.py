# ************************************************************
# File: app/services/medical_history_service.py
# ************************************************************

from typing import List


from app.schemas.medical_history import (
    MedicalHistoryCreate,
    MedicalHistoryUpdate,
    MedicalHistoryResponse,
    MedicalHistoryListResponse,
)


from app.repositories.medical_history_repository import (
    MedicalHistoryRepository,
)


from app.repositories.patient_repository import (
    PatientRepository,
)


from app.core.exceptions import (
    NotFoundException,
)




class MedicalHistoryService:
    """
    Medical History business logic layer.

    Responsibilities:
    - Manage patient medical records
    - Validate patient existence
    - Coordinate repositories
    - Convert ORM models to schemas
    """



    def __init__(
        self,
        db,
    ):

        self.repository = MedicalHistoryRepository(
            db
        )

        self.patient_repository = PatientRepository(
            db
        )



    # ========================================================
    # CREATE MEDICAL HISTORY
    # ========================================================

    def create(
        self,
        data: MedicalHistoryCreate,
    ) -> MedicalHistoryResponse:


        patient = (
            self.patient_repository
            .get_by_id(
                data.patient_id
            )
        )


        if not patient:

            raise NotFoundException(
                "Patient not found"
            )


        history = (
            self.repository
            .create(
                data
            )
        )


        return MedicalHistoryResponse.model_validate(
            history
        )



    # ========================================================
    # GET MEDICAL HISTORY BY ID
    # ========================================================

    def get_by_id(
        self,
        history_id: int,
    ) -> MedicalHistoryResponse:


        history = (
            self.repository
            .get_by_id(
                history_id
            )
        )


        if not history:

            raise NotFoundException(
                "Medical history record not found"
            )


        return MedicalHistoryResponse.model_validate(
            history
        )



    # ========================================================
    # GET PATIENT HISTORY
    # ========================================================

    def get_patient_history(
        self,
        patient_id: int,
    ) -> MedicalHistoryListResponse:


        patient = (
            self.patient_repository
            .get_by_id(
                patient_id
            )
        )


        if not patient:

            raise NotFoundException(
                "Patient not found"
            )



        records = (
            self.repository
            .get_by_patient(
                patient_id
            )
        )



        return MedicalHistoryListResponse(

            patient_id=patient_id,

            total=len(records),

            records=[
                MedicalHistoryResponse.model_validate(
                    record
                )
                for record in records
            ],
        )



    # ========================================================
    # UPDATE MEDICAL HISTORY
    # ========================================================

    def update(
        self,
        history_id: int,

        data: MedicalHistoryUpdate,
    ) -> MedicalHistoryResponse:


        history = (
            self.repository
            .get_by_id(
                history_id
            )
        )


        if not history:

            raise NotFoundException(
                "Medical history record not found"
            )



        update_data = (
            data
            .model_dump(
                exclude_unset=True
            )
        )


        updated_history = (
            self.repository
            .update(
                history,
                update_data,
            )
        )



        return MedicalHistoryResponse.model_validate(
            updated_history
        )



    # ========================================================
    # DELETE MEDICAL HISTORY
    # ========================================================

    def delete(
        self,
        history_id: int,
    ) -> bool:


        history = (
            self.repository
            .get_by_id(
                history_id
            )
        )


        if not history:

            raise NotFoundException(
                "Medical history record not found"
            )



        self.repository.delete(
            history
        )


        return True



    # ========================================================
    # SEARCH HISTORY
    # ========================================================

    def search(
        self,
        patient_id: int,
        keyword: str,
    ) -> List[MedicalHistoryResponse]:


        records = (
            self.repository
            .search(
                patient_id,
                keyword,
            )
        )


        return [

            MedicalHistoryResponse.model_validate(
                record
            )

            for record in records

        ]



    # ========================================================
    # LATEST MEDICAL RECORD
    # ========================================================

    def get_latest(
        self,
        patient_id: int,
    ) -> MedicalHistoryResponse:


        record = (
            self.repository
            .get_latest(
                patient_id
            )
        )


        if not record:

            raise NotFoundException(
                "No medical history found"
            )


        return MedicalHistoryResponse.model_validate(
            record
        )
