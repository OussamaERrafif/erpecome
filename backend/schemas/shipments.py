from datetime import datetime, date, time
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import ShipmentStatus, StatusCategory, AttemptStatus, FailureReason

# 5. Package & Shipment Management

class ShipmentBase(BaseModel):
    route_id: UUID
    shipment_number: str = Field(..., max_length=100)
    
    # Carrier Information
    carrier_id: UUID
    service_id: UUID
    tracking_number: Optional[str] = Field(None, max_length=100)
    
    # Package Details
    package_weight_kg: Optional[Decimal] = None
    package_length_cm: Optional[Decimal] = None
    package_width_cm: Optional[Decimal] = None
    package_height_cm: Optional[Decimal] = None
    packaging_type: Optional[str] = Field(None, max_length=100)
    
    # Shipping Labels
    label_url: Optional[str] = Field(None, max_length=500)
    commercial_invoice_url: Optional[str] = Field(None, max_length=500)
    
    # Status Tracking
    shipment_status: ShipmentStatus = ShipmentStatus.LABEL_CREATED
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    
    # Customs (International)
    customs_value: Optional[Decimal] = None
    customs_description: Optional[str] = None
    hs_code: Optional[str] = Field(None, max_length=100)

class ShipmentCreate(ShipmentBase):
    pass

class ShipmentUpdate(BaseModel):
    tracking_number: Optional[str] = Field(None, max_length=100)
    shipment_status: Optional[ShipmentStatus] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    package_weight_kg: Optional[Decimal] = None

class Shipment(ShipmentBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ShipmentPackageBase(BaseModel):
    shipment_id: UUID
    package_number: int = 1
    tracking_number: Optional[str] = Field(None, max_length=100)
    
    # Dimensions
    weight_kg: Optional[Decimal] = None
    length_cm: Optional[Decimal] = None
    width_cm: Optional[Decimal] = None
    height_cm: Optional[Decimal] = None
    label_url: Optional[str] = Field(None, max_length=500)

class ShipmentPackageCreate(ShipmentPackageBase):
    pass

class ShipmentPackageUpdate(BaseModel):
    tracking_number: Optional[str] = Field(None, max_length=100)
    weight_kg: Optional[Decimal] = None

class ShipmentPackage(ShipmentPackageBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class PackageItemBase(BaseModel):
    package_id: UUID
    fulfillment_item_id: UUID
    quantity: int = Field(..., gt=0)

class PackageItemCreate(PackageItemBase):
    pass

class PackageItem(PackageItemBase):
    class Config:
        from_attributes = True

# 6. Tracking & Delivery Management

class TrackingEventBase(BaseModel):
    shipment_id: UUID
    event_date: datetime
    event_timezone: str = Field(default="UTC", max_length=50)
    
    # Event Details
    event_code: Optional[str] = Field(None, max_length=100)
    event_description: Optional[str] = Field(None, max_length=255)
    event_location: Optional[str] = Field(None, max_length=255)
    event_city: Optional[str] = Field(None, max_length=100)
    event_state: Optional[str] = Field(None, max_length=100)
    event_postal_code: Optional[str] = Field(None, max_length=20)
    event_country: Optional[str] = Field(None, max_length=2)
    
    # Status Impact
    status_category: StatusCategory = StatusCategory.IN_TRANSIT
    is_exception: bool = False
    exception_description: Optional[str] = None
    
    # Additional Data
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    carrier_metadata: Optional[Dict[str, Any]] = None

class TrackingEventCreate(TrackingEventBase):
    pass

class TrackingEvent(TrackingEventBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class DeliveryAttemptBase(BaseModel):
    shipment_id: UUID
    attempt_number: int = 1
    attempt_date: date
    attempt_time: Optional[time] = None
    attempt_status: AttemptStatus = AttemptStatus.FAILED
    
    # Failure Reasons
    failure_reason: Optional[FailureReason] = None
    failure_notes: Optional[str] = None
    
    # Reschedule Information
    rescheduled_date: Optional[date] = None
    rescheduled_notes: Optional[str] = None
    
    # Driver Information
    driver_name: Optional[str] = Field(None, max_length=255)
    driver_notes: Optional[str] = None

class DeliveryAttemptCreate(DeliveryAttemptBase):
    pass

class DeliveryAttemptUpdate(BaseModel):
    attempt_status: Optional[AttemptStatus] = None
    rescheduled_date: Optional[date] = None
    driver_notes: Optional[str] = None

class DeliveryAttempt(DeliveryAttemptBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True