from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin, SoftDeleteMixin
from .enums import AddressType

# 2. Address Management

class AddressBase(BaseModel):
    user_id: UUID
    address_type: AddressType = AddressType.SHIPPING
    is_default: bool = False
    recipient_name: Optional[str] = Field(None, max_length=255)
    company_name: Optional[str] = Field(None, max_length=255)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: str = Field(..., max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country_code: str = Field(..., max_length=2)
    is_validated: bool = False
    validation_response: Optional[Dict[str, Any]] = None

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseModel):
    address_type: Optional[AddressType] = None
    is_default: Optional[bool] = None
    recipient_name: Optional[str] = Field(None, max_length=255)
    company_name: Optional[str] = Field(None, max_length=255)
    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state_province: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country_code: Optional[str] = Field(None, max_length=2)

class Address(AddressBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    class Config:
        from_attributes = True