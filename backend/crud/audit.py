from typing import Any, Dict, Optional, Union, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from models.audit import AuditLog, AuditLogSummary, SecurityEvent
from schemas.audit import AuditLogCreate, AuditLogSummaryCreate
from crud.base import CRUDBase

class CRUDAuditLog(CRUDBase[AuditLog, AuditLogCreate, Dict[str, Any]]):
    def create(self, db: Session, *, obj_in: AuditLogCreate) -> AuditLog:
        try:
            return super().create(db, obj_in=obj_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_create(self, db: Session, *, objs_in: List[AuditLogCreate]) -> List[AuditLog]:
        try:
            return super().bulk_create(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_update(self, db: Session, *, objs_in: List[Dict[str, Any]]) -> List[AuditLog]:
        try:
            return super().bulk_update(db, objs_in=objs_in)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

    def bulk_delete(self, db: Session, *, ids: List[Any]) -> int:
        try:
            return super().bulk_delete(db, ids=ids)
        except SQLAlchemyError as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(e)}"
            )

audit_log = CRUDAuditLog(AuditLog)

class CRUDAuditLogSummary(CRUDBase[AuditLogSummary, AuditLogSummaryCreate, Dict[str, Any]]):
    pass

audit_log_summary = CRUDAuditLogSummary(AuditLogSummary)

class CRUDSecurityEvent(CRUDBase[SecurityEvent, Dict[str, Any], Dict[str, Any]]):
    pass

security_event = CRUDSecurityEvent(SecurityEvent)
