# app/services/medical_record_service.py

from sqlalchemy.orm import Session  # type: ignore[import-not-found]
from ..models.medical_record import MedicalRecord
from ..models.user import User
from ..schemas.medical_records import MedicalRecordCreate, MedicalRecordUpdate  # type: ignore[import-not-found]
from ..core.exceptions import NotFoundException, ForbiddenException

class MedicalRecordService:

    @staticmethod
    def create_medical_record(db: Session, record_data: MedicalRecordCreate, user: User) -> MedicalRecord:
        if user.role not in ['doctor', 'admin']:
            raise ForbiddenException("You do not have permission to create medical records.")
        
        new_record = MedicalRecord(**record_data.dict())
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return new_record
    
    @staticmethod
    def get_medical_record_by_id(db: Session, record_id: int, user: User) -> MedicalRecord:
        record = db.query(MedicalRecord).filter(MedicalRecord.record_id == record_id).first()
        if not record:
            raise NotFoundException("Medical record not found.")
        
        if user.role not in ['doctor', 'admin'] and record.patient_id != user.user_id:
            raise ForbiddenException("You do not have permission to view this medical record.")
        
        return record
    
    @staticmethod
    def update_medical_record(db: Session, record_id: int, record_data: MedicalRecordUpdate, user: User) -> MedicalRecord:
        record = db.query(MedicalRecord).filter(MedicalRecord.record_id == record_id).first()
        if not record:
            raise NotFoundException("Medical record not found.")
        
        if user.role not in ['doctor', 'admin']:
            raise ForbiddenException("You do not have permission to update medical records.")
        
        updates = record_data.dict(exclude_unset=True)
        # A record's identity and patient association must not be changed by an update.
        immutable_fields = {'record_id', 'patient_id'}
        if immutable_fields.intersection(updates):
            raise ForbiddenException("Medical record identity and patient association cannot be changed.")

        for key, value in updates.items():
            setattr(record, key, value)
        
        db.commit()
        db.refresh(record)
        return record
    
    @staticmethod
    def delete_medical_record(db: Session, record_id: int, user: User) -> None:
        record = db.query(MedicalRecord).filter(MedicalRecord.record_id == record_id).first()
        if not record:
            raise NotFoundException("Medical record not found.")
        
        if user.role != 'admin':
            raise ForbiddenException("You do not have permission to delete medical records.")
        
        db.delete(record)
        db.commit()

