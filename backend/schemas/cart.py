from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin

# 6. Shopping Cart

class CartBase(BaseModel):
    client_id: UUID
    session_id: Optional[str] = Field(None, max_length=255)
    total_items: int = 0
    total_amount: Decimal = Field(default=0, ge=0)
    currency: str = Field(default="USD", max_length=3)
    expires_at: Optional[datetime] = None

class CartCreate(CartBase):
    pass

class CartUpdate(BaseModel):
    total_items: Optional[int] = None
    total_amount: Optional[Decimal] = None
    currency: Optional[str] = None

class Cart(CartBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class CartItemBase(BaseModel):
    cart_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(default=1, gt=0)
    unit_price: Decimal = Field(..., ge=0)
    total_price: Decimal = Field(..., ge=0)
    product_name: str = Field(..., max_length=255)
    variant_attributes: Optional[Dict[str, Any]] = None
    is_selected: bool = True

class CartItemCreate(BaseModel):
    """Simplified schema for adding items to cart via POST /carts/{cart_id}/items/"""
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(default=1, gt=0)
    unit_price: Optional[Decimal] = Field(None, ge=0)
    product_name: Optional[str] = Field(None, max_length=255)
    variant_attributes: Optional[Dict[str, Any]] = None
    is_selected: bool = True

class CartItemUpdate(BaseModel):
    quantity: Optional[int] = None
    unit_price: Optional[Decimal] = None
    total_price: Optional[Decimal] = None
    product_name: Optional[str] = Field(None, max_length=255)
    variant_attributes: Optional[Dict[str, Any]] = None
    is_selected: Optional[bool] = None

class CartItem(CartItemBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True