from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import PickStatus, PickItemStatus

# 8. Pick, Pack, and Ship Operations

class PickListBase(BaseModel):
    fulfillment_center_id: UUID
    pick_list_number: str = Field(..., max_length=100)
    
    # Assignment
    assigned_to: Optional[UUID] = None
    
    # Status
    pick_status: PickStatus = PickStatus.PENDING
    
    # Timing
    due_date: Optional[date] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Performance
    total_items: int = Field(default=0, ge=0)
    total_locations: int = Field(default=0, ge=0)
    estimated_duration_minutes: Optional[int] = None

class PickListCreate(PickListBase):
    pass

class PickListUpdate(BaseModel):
    assigned_to: Optional[UUID] = None
    pick_status: Optional[PickStatus] = None
    due_date: Optional[date] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class PickList(PickListBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class PickListItemBase(BaseModel):
    pick_list_id: UUID
    fulfillment_item_id: UUID
    location_id: UUID
    
    quantity_to_pick: int = Field(..., gt=0)
    quantity_picked: int = Field(default=0, ge=0)
    
    # Pick Sequence
    sequence_order: int = Field(default=0, ge=0)
    zone_code: Optional[str] = Field(None, max_length=50)
    
    # Status
    pick_status: PickItemStatus = PickItemStatus.PENDING
    
    # Actual Pick
    actual_location_id: Optional[UUID] = None
    picked_at: Optional[datetime] = None
    picker_notes: Optional[str] = None

class PickListItemCreate(PickListItemBase):
    pass

class PickListItemUpdate(BaseModel):
    quantity_picked: Optional[int] = None
    pick_status: Optional[PickItemStatus] = None
    picked_at: Optional[datetime] = None
    picker_notes: Optional[str] = None

class PickListItem(PickListItemBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class PackingStationBase(BaseModel):
    fulfillment_center_id: UUID
    station_code: str = Field(..., max_length=50)
    station_name: Optional[str] = Field(None, max_length=255)
    is_active: bool = True
    
    # Equipment
    has_scale: bool = False
    has_printer: bool = False
    supported_package_sizes: Optional[List[str]] = None

class PackingStationCreate(PackingStationBase):
    pass

class PackingStationUpdate(BaseModel):
    station_name: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    has_scale: Optional[bool] = None
    has_printer: Optional[bool] = None

class PackingStation(PackingStationBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class PackingSessionBase(BaseModel):
    station_id: UUID
    route_id: UUID
    packed_by: UUID
    
    # Package Details
    package_weight_kg: Optional[Decimal] = None
    package_length_cm: Optional[Decimal] = None
    package_width_cm: Optional[Decimal] = None
    package_height_cm: Optional[Decimal] = None
    
    # Materials Used
    box_type: Optional[str] = Field(None, max_length=100)
    packaging_materials: Optional[List[str]] = None
    
    # Quality Check
    quality_check_performed: bool = False
    quality_check_passed: bool = False
    quality_notes: Optional[str] = None
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class PackingSessionCreate(PackingSessionBase):
    pass

class PackingSessionUpdate(BaseModel):
    package_weight_kg: Optional[Decimal] = None
    quality_check_performed: Optional[bool] = None
    quality_check_passed: Optional[bool] = None
    quality_notes: Optional[str] = None
    completed_at: Optional[datetime] = None

class PackingSession(PackingSessionBase, BaseModelWithUUID):
    class Config:
        from_attributes = True