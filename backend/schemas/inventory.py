from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import TransactionType, ReferenceType

# 4. Inventory Management

class InventoryTransactionBase(BaseModel):
    product_id: UUID
    variant_id: Optional[UUID] = None
    transaction_type: TransactionType
    quantity_change: int
    quantity_after: int
    unit_cost: Optional[Decimal] = None
    reference_type: Optional[ReferenceType] = None
    reference_id: Optional[UUID] = None
    notes: Optional[str] = None
    created_by: Optional[UUID] = None

class InventoryTransactionCreate(InventoryTransactionBase):
    pass

class InventoryTransaction(InventoryTransactionBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class StockLocationBase(BaseModel):
    location_name: str = Field(..., max_length=255)
    location_code: str = Field(..., max_length=50)
    address_line1: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country_code: Optional[str] = Field(None, max_length=2)
    is_active: bool = True
    is_primary: bool = False

class StockLocationCreate(StockLocationBase):
    pass

class StockLocationUpdate(BaseModel):
    location_name: Optional[str] = Field(None, max_length=255)
    address_line1: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    is_primary: Optional[bool] = None

class StockLocation(StockLocationBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class LocationStockBase(BaseModel):
    location_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = 5

class LocationStockCreate(LocationStockBase):
    pass

class LocationStockUpdate(BaseModel):
    quantity: Optional[int] = None
    low_stock_threshold: Optional[int] = None

class LocationStock(LocationStockBase):
    class Config:
        from_attributes = True