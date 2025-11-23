from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import ExceptionType, ExceptionSeverity

# 10. Fulfillment Performance & Analytics

class FulfillmentMetricBase(BaseModel):
    fulfillment_center_id: UUID
    metric_date: date
    metric_type: str = Field(..., max_length=50)
    
    # Values
    actual_value: Optional[Decimal] = None
    target_value: Optional[Decimal] = None
    unit: Optional[str] = Field(None, max_length=50)

class FulfillmentMetricCreate(FulfillmentMetricBase):
    pass

class FulfillmentMetricUpdate(BaseModel):
    actual_value: Optional[Decimal] = None
    target_value: Optional[Decimal] = None

class FulfillmentMetric(FulfillmentMetricBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class FulfillmentExceptionBase(BaseModel):
    route_id: Optional[UUID] = None
    fulfillment_center_id: UUID
    
    # Exception Details
    exception_type: ExceptionType
    exception_severity: ExceptionSeverity = ExceptionSeverity.MEDIUM
    exception_description: Optional[str] = None
    
    # Resolution
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None

class FulfillmentExceptionCreate(FulfillmentExceptionBase):
    pass

class FulfillmentExceptionUpdate(BaseModel):
    exception_severity: Optional[ExceptionSeverity] = None
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None

class FulfillmentException(FulfillmentExceptionBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True