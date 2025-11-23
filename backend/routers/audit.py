from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.audit import (
    AuditLog, AuditLogCreate,
    AuditLogSummary, AuditLogSummaryCreate,
    SecurityEvent, SecurityEventCreate, SecurityEventUpdate
)
from crud.audit import audit_log, audit_log_summary, security_event

router = APIRouter()

# Audit Log endpoints
@router.get("/audit-logs/", response_model=List[AuditLog])
def read_audit_logs(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve audit logs.
    """
    logs = audit_log.get_multi(db, skip=skip, limit=limit)
    return logs

@router.post("/audit-logs/", response_model=AuditLog)
def create_audit_log(
    *,
    db: Session = Depends(get_db),
    log_in: AuditLogCreate
) -> Any:
    """
    Create new audit log.
    """
    log_obj = audit_log.create(db, obj_in=log_in)
    return log_obj

@router.get("/audit-logs/{log_id}", response_model=AuditLog)
def read_audit_log(
    *,
    db: Session = Depends(get_db),
    log_id: str
) -> Any:
    """
    Get audit log by ID.
    """
    log_obj = audit_log.get(db, id=log_id)
    if not log_obj:
        raise HTTPException(status_code=404, detail="Audit log not found")
    return log_obj

# Audit Log Summary endpoints
@router.get("/audit-log-summaries/", response_model=List[AuditLogSummary])
def read_audit_log_summaries(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve audit log summaries.
    """
    summaries = audit_log_summary.get_multi(db, skip=skip, limit=limit)
    return summaries

@router.post("/audit-log-summaries/", response_model=AuditLogSummary)
def create_audit_log_summary(
    *,
    db: Session = Depends(get_db),
    summary_in: AuditLogSummaryCreate
) -> Any:
    """
    Create new audit log summary.
    """
    summary_obj = audit_log_summary.create(db, obj_in=summary_in)
    return summary_obj

@router.get("/audit-log-summaries/{summary_id}", response_model=AuditLogSummary)
def read_audit_log_summary(
    *,
    db: Session = Depends(get_db),
    summary_id: str
) -> Any:
    """
    Get audit log summary by ID.
    """
    summary_obj = audit_log_summary.get(db, id=summary_id)
    if not summary_obj:
        raise HTTPException(status_code=404, detail="Audit log summary not found")
    return summary_obj

# Security Event endpoints
@router.get("/security-events/", response_model=List[SecurityEvent])
def read_security_events(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> Any:
    """
    Retrieve security events.
    """
    events = security_event.get_multi(db, skip=skip, limit=limit)
    return events

@router.post("/security-events/", response_model=SecurityEvent)
def create_security_event(
    *,
    db: Session = Depends(get_db),
    event_in: SecurityEventCreate
) -> Any:
    """
    Create new security event.
    """
    event_obj = security_event.create(db, obj_in=event_in)
    return event_obj

@router.get("/security-events/{event_id}", response_model=SecurityEvent)
def read_security_event(
    *,
    db: Session = Depends(get_db),
    event_id: str
) -> Any:
    """
    Get security event by ID.
    """
    event_obj = security_event.get(db, id=event_id)
    if not event_obj:
        raise HTTPException(status_code=404, detail="Security event not found")
    return event_obj

@router.put("/security-events/{event_id}", response_model=SecurityEvent)
def update_security_event(
    *,
    db: Session = Depends(get_db),
    event_id: str,
    event_in: SecurityEventUpdate
) -> Any:
    """
    Update a security event.
    """
    event_obj = security_event.get(db, id=event_id)
    if not event_obj:
        raise HTTPException(status_code=404, detail="Security event not found")
    event_obj = security_event.update(db, db_obj=event_obj, obj_in=event_in)
    return event_obj

@router.delete("/security-events/{event_id}", response_model=SecurityEvent)
def delete_security_event(
    *,
    db: Session = Depends(get_db),
    event_id: str
) -> Any:
    """
    Delete a security event.
    """
    event_obj = security_event.get(db, id=event_id)
    if not event_obj:
        raise HTTPException(status_code=404, detail="Security event not found")
    event_obj = security_event.remove(db, id=event_id)
    return event_obj

# Bulk operations for Audit Logs
@router.post("/audit-logs/bulk", response_model=List[AuditLog])
def bulk_create_audit_logs(
    *,
    db: Session = Depends(get_db),
    logs_in: List[AuditLogCreate]
) -> Any:
    """
    Create multiple audit logs at once.
    """
    return audit_log.bulk_create(db, objs_in=logs_in)

@router.put("/audit-logs/bulk", response_model=List[AuditLog])
def bulk_update_audit_logs(
    *,
    db: Session = Depends(get_db),
    logs_in: List[dict]
) -> Any:
    """
    Update multiple audit logs at once. Each object must contain 'id' field.
    """
    return audit_log.bulk_update(db, objs_in=logs_in)

@router.delete("/audit-logs/bulk")
def bulk_delete_audit_logs(
    *,
    db: Session = Depends(get_db),
    ids: List[str]
) -> Any:
    """
    Delete multiple audit logs by their IDs.
    """
    count = audit_log.bulk_delete(db, ids=ids)
    return {"deleted_count": count}
