from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

from .base import BaseModelWithUUID, TimestampMixin
from .enums import POStatus

# 5. Suppliers & Purchasing

class SupplierBase(BaseModel):
    supplier_name: str = Field(..., max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=30)
    website: Optional[str] = Field(None, max_length=500)
    address: Optional[Dict[str, Any]] = None
    tax_id: Optional[str] = Field(None, max_length=100)
    payment_terms: Optional[str] = Field(None, max_length=100)
    lead_time_days: int = 7
    is_active: bool = True

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(BaseModel):
    supplier_name: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=30)
    is_active: Optional[bool] = None

class Supplier(SupplierBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class PurchaseOrderBase(BaseModel):
    po_number: str = Field(..., max_length=100)
    supplier_id: UUID
    status: POStatus = POStatus.DRAFT
    location_id: UUID
    total_amount: Optional[Decimal] = None
    tax_amount: Decimal = Field(default=0, ge=0)
    shipping_cost: Decimal = Field(default=0, ge=0)
    order_date: Optional[date] = None
    expected_delivery: Optional[date] = None
    notes: Optional[str] = None
    created_by: UUID

class PurchaseOrderCreate(PurchaseOrderBase):
    pass

class PurchaseOrderUpdate(BaseModel):
    status: Optional[POStatus] = None
    total_amount: Optional[Decimal] = None
    order_date: Optional[date] = None
    expected_delivery: Optional[date] = None
    notes: Optional[str] = None

class PurchaseOrder(PurchaseOrderBase, BaseModelWithUUID, TimestampMixin):
    received_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PurchaseOrderItemBase(BaseModel):
    po_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity_ordered: int = Field(..., gt=0)
    quantity_received: int = Field(default=0, ge=0)
    unit_cost: Decimal = Field(..., ge=0)
    total_cost: Decimal = Field(..., ge=0)

class PurchaseOrderItemCreate(PurchaseOrderItemBase):
    pass

class PurchaseOrderItemUpdate(BaseModel):
    quantity_received: Optional[int] = None
    unit_cost: Optional[Decimal] = None
    total_cost: Optional[Decimal] = None

class PurchaseOrderItem(PurchaseOrderItemBase, BaseModelWithUUID):
    class Config:
        from_attributes = True