from datetime import datetime, time
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import CenterType

# 1. Fulfillment Centers & Warehouses

class FulfillmentCenterBase(BaseModel):
    center_code: str = Field(..., max_length=50)
    center_name: str = Field(..., max_length=255)
    center_type: CenterType = CenterType.WAREHOUSE
    
    # Contact Information
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=30)
    
    # Address
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: str = Field(..., max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country_code: str = Field(..., max_length=2)
    
    # Operational Details
    timezone: str = Field(default="UTC", max_length=50)
    operating_hours: Optional[Dict[str, Any]] = None
    processing_capacity: Optional[int] = None
    is_active: bool = True
    is_primary: bool = False
    
    # Shipping Capabilities
    supported_carriers: Optional[List[str]] = None
    packaging_types: Optional[List[str]] = None
    max_weight_kg: Optional[Decimal] = None
    max_dimensions: Optional[str] = Field(None, max_length=100)
    
    # Service Level Agreements
    same_day_cutoff_time: Optional[time] = None
    next_day_cutoff_time: Optional[time] = None
    processing_time_hours: int = 24

class FulfillmentCenterCreate(FulfillmentCenterBase):
    pass

class FulfillmentCenterUpdate(BaseModel):
    center_name: Optional[str] = Field(None, max_length=255)
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[str] = Field(None, max_length=255)
    contact_phone: Optional[str] = Field(None, max_length=30)
    is_active: Optional[bool] = None
    is_primary: Optional[bool] = None
    processing_capacity: Optional[int] = None

class FulfillmentCenter(FulfillmentCenterBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True