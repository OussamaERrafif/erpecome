from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

# Base models with common fields

class BaseModelWithUUID(BaseModel):
    id: UUID
    public_id: Optional[str] = None

class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: Optional[datetime] = None

class SoftDeleteMixin(BaseModel):
    deleted_at: Optional[datetime] = None