from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import ReturnStatus, RefundStatus, ReturnReason, ReturnCondition

# 9. Returns & Refunds

class ReturnBase(BaseModel):
    order_id: UUID
    client_id: UUID
    return_reason: ReturnReason
    return_condition: ReturnCondition
    status: ReturnStatus = ReturnStatus.REQUESTED
    requested_amount: Decimal = Field(..., ge=0)
    approved_amount: Optional[Decimal] = None
    refund_amount: Optional[Decimal] = None
    customer_notes: Optional[str] = None
    admin_notes: Optional[str] = None
    tracking_number: Optional[str] = Field(None, max_length=100)
    carrier: Optional[str] = Field(None, max_length=100)
    estimated_refund_date: Optional[date] = None
    actual_refund_date: Optional[datetime] = None

class ReturnCreate(ReturnBase):
    return_items: List['ReturnItemCreate']

class ReturnUpdate(BaseModel):
    status: Optional[ReturnStatus] = None
    approved_amount: Optional[Decimal] = None
    refund_amount: Optional[Decimal] = None
    admin_notes: Optional[str] = None
    tracking_number: Optional[str] = Field(None, max_length=100)
    carrier: Optional[str] = Field(None, max_length=100)
    estimated_refund_date: Optional[date] = None
    actual_refund_date: Optional[datetime] = None

class Return(ReturnBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ReturnItemBase(BaseModel):
    return_id: UUID
    order_item_id: UUID
    quantity: int = Field(..., gt=0)
    reason: ReturnReason
    condition: ReturnCondition
    refund_amount: Decimal = Field(..., ge=0)
    notes: Optional[str] = None

class ReturnItemCreate(ReturnItemBase):
    pass

class ReturnItemUpdate(BaseModel):
    quantity: Optional[int] = None
    refund_amount: Optional[Decimal] = None
    notes: Optional[str] = None

class ReturnItem(ReturnItemBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class RefundBase(BaseModel):
    return_id: UUID
    payment_id: UUID
    amount: Decimal = Field(..., ge=0)
    status: RefundStatus = RefundStatus.PENDING
    gateway_refund_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None
    processed_at: Optional[datetime] = None

class RefundCreate(RefundBase):
    pass

class RefundUpdate(BaseModel):
    status: Optional[RefundStatus] = None
    gateway_refund_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None
    processed_at: Optional[datetime] = None

class Refund(RefundBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

# Forward references for circular imports
ReturnCreate.model_rebuild()
ReturnItemCreate.model_rebuild()