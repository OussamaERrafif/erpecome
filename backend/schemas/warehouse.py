from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import LocationType

# 7. Warehouse Management System (WMS) Integration

class WarehouseLocationBase(BaseModel):
    fulfillment_center_id: UUID
    location_code: str = Field(..., max_length=50)
    location_type: LocationType = LocationType.SHELF
    
    # Location Properties
    zone_code: Optional[str] = Field(None, max_length=50)
    aisle_code: Optional[str] = Field(None, max_length=50)
    bay_code: Optional[str] = Field(None, max_length=50)
    level_code: Optional[str] = Field(None, max_length=50)
    
    # Capacity
    max_weight_kg: Optional[Decimal] = None
    max_volume_cubic_cm: Optional[Decimal] = None
    current_utilization: Decimal = Field(default=0, ge=0, le=100)
    
    # Status
    is_active: bool = True
    is_overflow: bool = False

class WarehouseLocationCreate(WarehouseLocationBase):
    pass

class WarehouseLocationUpdate(BaseModel):
    location_type: Optional[LocationType] = None
    is_active: Optional[bool] = None
    current_utilization: Optional[Decimal] = None

class WarehouseLocation(WarehouseLocationBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class LocationInventoryBase(BaseModel):
    location_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    
    quantity_available: int = Field(default=0, ge=0)
    quantity_allocated: int = Field(default=0, ge=0)
    quantity_on_hold: int = Field(default=0, ge=0)
    
    # Replenishment
    reorder_point: int = Field(default=0, ge=0)
    max_capacity: Optional[int] = None
    
    # Batch Information (for FIFO)
    batch_number: Optional[str] = Field(None, max_length=100)
    received_date: Optional[date] = None
    expiration_date: Optional[date] = None

class LocationInventoryCreate(LocationInventoryBase):
    pass

class LocationInventoryUpdate(BaseModel):
    quantity_available: Optional[int] = None
    quantity_allocated: Optional[int] = None
    quantity_on_hold: Optional[int] = None
    reorder_point: Optional[int] = None

class LocationInventory(LocationInventoryBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True