from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
import uuid
from config import settings

Base = declarative_base()

class BaseModelWithUUID:
    if settings.DATABASE_TYPE.lower() == "postgresql":
        id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    else:  # sqlite
        id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)

class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class SoftDeleteMixin:
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)