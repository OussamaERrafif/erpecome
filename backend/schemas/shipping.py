from datetime import datetime, time
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import CarrierType, IntegrationType, RateType

# 2. Shipping Carriers & Services

class ShippingCarrierBase(BaseModel):
    carrier_code: str = Field(..., max_length=50)
    carrier_name: str = Field(..., max_length=255)
    carrier_type: CarrierType = CarrierType.PARCEL
    website: Optional[str] = Field(None, max_length=500)
    customer_service_phone: Optional[str] = Field(None, max_length=30)
    is_active: bool = True
    supports_tracking: bool = True
    supports_insurance: bool = True
    integration_type: IntegrationType = IntegrationType.MANUAL
    api_credentials: Optional[Dict[str, Any]] = None

class ShippingCarrierCreate(ShippingCarrierBase):
    pass

class ShippingCarrierUpdate(BaseModel):
    carrier_name: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=500)
    customer_service_phone: Optional[str] = Field(None, max_length=30)
    is_active: Optional[bool] = None
    integration_type: Optional[IntegrationType] = None

class ShippingCarrier(ShippingCarrierBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class ShippingServiceBase(BaseModel):
    carrier_id: UUID
    service_code: str = Field(..., max_length=50)
    service_name: str = Field(..., max_length=255)
    service_description: Optional[str] = None
    
    # Delivery Specifications
    estimated_days_min: Optional[int] = None
    estimated_days_max: Optional[int] = None
    is_expedited: bool = False
    is_international: bool = False
    
    # Package Constraints
    max_weight_kg: Optional[Decimal] = None
    max_length_cm: Optional[Decimal] = None
    max_width_cm: Optional[Decimal] = None
    max_height_cm: Optional[Decimal] = None
    
    # Special Handling
    requires_signature: bool = False
    is_insured: bool = False
    has_delivery_confirmation: bool = True
    is_active: bool = True

class ShippingServiceCreate(ShippingServiceBase):
    pass

class ShippingServiceUpdate(BaseModel):
    service_name: Optional[str] = Field(None, max_length=255)
    service_description: Optional[str] = None
    estimated_days_min: Optional[int] = None
    estimated_days_max: Optional[int] = None
    is_expedited: Optional[bool] = None
    is_active: Optional[bool] = None

class ShippingService(ShippingServiceBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

# 3. Shipping Zones & Rates

class ShippingZoneBase(BaseModel):
    zone_name: str = Field(..., max_length=255)
    zone_description: Optional[str] = None
    country_codes: Optional[List[str]] = None
    postal_code_ranges: Optional[List[str]] = None
    is_active: bool = True

class ShippingZoneCreate(ShippingZoneBase):
    pass

class ShippingZoneUpdate(BaseModel):
    zone_name: Optional[str] = Field(None, max_length=255)
    zone_description: Optional[str] = None
    is_active: Optional[bool] = None

class ShippingZone(ShippingZoneBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class ShippingRateBase(BaseModel):
    zone_id: UUID
    carrier_id: UUID
    service_id: UUID
    fulfillment_center_id: UUID
    
    # Rate Calculation
    rate_type: RateType = RateType.FLAT
    base_rate: Decimal = Field(..., ge=0)
    per_kg_rate: Decimal = Field(default=0, ge=0)
    per_item_rate: Decimal = Field(default=0, ge=0)
    free_shipping_threshold: Optional[Decimal] = None
    
    # Handling Fees
    handling_fee: Decimal = Field(default=0, ge=0)
    insurance_rate: Decimal = Field(default=0, ge=0)
    
    # Minimum/Maximum Charges
    minimum_charge: Optional[Decimal] = None
    maximum_charge: Optional[Decimal] = None
    
    # Applicability
    is_domestic: bool = True
    is_international: bool = False
    
    # Timing
    cutoff_time: Optional[time] = None
    processing_days: int = 1
    
    is_active: bool = True
    valid_until: Optional[datetime] = None

class ShippingRateCreate(ShippingRateBase):
    pass

class ShippingRateUpdate(BaseModel):
    base_rate: Optional[Decimal] = None
    per_kg_rate: Optional[Decimal] = None
    per_item_rate: Optional[Decimal] = None
    free_shipping_threshold: Optional[Decimal] = None
    handling_fee: Optional[Decimal] = None
    insurance_rate: Optional[Decimal] = None
    is_active: Optional[bool] = None
    valid_until: Optional[datetime] = None

class ShippingRate(ShippingRateBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True