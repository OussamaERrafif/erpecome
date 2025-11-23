from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import PaymentStatus, PaymentMethod, PaymentGateway, TransactionType

# 8. Payments

class PaymentBase(BaseModel):
    order_id: UUID
    amount: Decimal = Field(..., ge=0)
    currency: str = Field(default="USD", max_length=3)
    payment_method: PaymentMethod
    payment_gateway: PaymentGateway
    gateway_transaction_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    status: PaymentStatus = PaymentStatus.PENDING
    failure_reason: Optional[str] = None
    refunded_amount: Decimal = Field(default=0, ge=0)
    processing_fee: Decimal = Field(default=0, ge=0)

class PaymentCreate(PaymentBase):
    pass

class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    gateway_transaction_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None
    refunded_amount: Optional[Decimal] = None

class Payment(PaymentBase, BaseModelWithUUID, TimestampMixin):
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PaymentRefundBase(BaseModel):
    payment_id: UUID
    amount: Decimal = Field(..., ge=0)
    reason: Optional[str] = Field(None, max_length=500)
    gateway_refund_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    status: PaymentStatus = PaymentStatus.PENDING

class PaymentRefundCreate(PaymentRefundBase):
    pass

class PaymentRefundUpdate(BaseModel):
    gateway_refund_id: Optional[str] = Field(None, max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    status: Optional[PaymentStatus] = None

class PaymentRefund(PaymentRefundBase, BaseModelWithUUID, TimestampMixin):
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class PaymentTransactionBase(BaseModel):
    payment_id: Optional[UUID] = None
    refund_id: Optional[UUID] = None
    transaction_type: TransactionType
    amount: Decimal = Field(..., ge=0)
    currency: str = Field(default="USD", max_length=3)
    gateway_transaction_id: str = Field(..., max_length=255)
    gateway_response: Optional[Dict[str, Any]] = None
    status: PaymentStatus = PaymentStatus.PENDING
    description: Optional[str] = Field(None, max_length=500)

class PaymentTransactionCreate(PaymentTransactionBase):
    pass

class PaymentTransactionUpdate(BaseModel):
    gateway_response: Optional[Dict[str, Any]] = None
    status: Optional[PaymentStatus] = None

class PaymentTransaction(PaymentTransactionBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class PaymentMethodBase(BaseModel):
    user_id: UUID
    payment_method_type: PaymentMethod
    is_default: bool = False
    is_active: bool = True
    
    # Card details (if applicable)
    card_last_four: Optional[str] = Field(None, max_length=4)
    card_brand: Optional[str] = Field(None, max_length=50)
    card_expiry_month: Optional[int] = Field(None, ge=1, le=12)
    card_expiry_year: Optional[int] = Field(None, ge=2023)
    
    # PayPal/Bank details (if applicable)
    paypal_email: Optional[str] = Field(None, max_length=255)
    bank_account_last_four: Optional[str] = Field(None, max_length=4)
    bank_routing_number: Optional[str] = Field(None, max_length=50)
    
    # Gateway specific
    gateway_customer_id: Optional[str] = Field(None, max_length=255)
    gateway_payment_method_id: Optional[str] = Field(None, max_length=255)

class PaymentMethodCreate(PaymentMethodBase):
    pass

class PaymentMethodUpdate(BaseModel):
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None

class PaymentMethod(PaymentMethodBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True