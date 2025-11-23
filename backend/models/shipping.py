from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Numeric, JSON, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, TimestampMixin

# 2. Shipping Carriers & Services

class ShippingCarrier(Base, TimestampMixin):
    __tablename__ = "shipping_carriers"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    carrier_code = Column(String(50), nullable=False, unique=True)
    carrier_name = Column(String(255), nullable=False)
    carrier_type = Column(String(50), nullable=False, default="parcel")
    website = Column(String(500))
    customer_service_phone = Column(String(30))
    is_active = Column(Boolean, default=True)
    supports_tracking = Column(Boolean, default=True)
    supports_insurance = Column(Boolean, default=True)
    integration_type = Column(String(50), default="manual")
    api_credentials = Column(JSON)

    # Relationships
    services = relationship("ShippingService", back_populates="carrier", foreign_keys="ShippingService.carrier_id")
    shipping_rates = relationship("ShippingRate", back_populates="carrier", foreign_keys="ShippingRate.carrier_id")

class ShippingService(Base, TimestampMixin):
    __tablename__ = "shipping_services"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    carrier_id = Column(UUID(as_uuid=True), ForeignKey("shipping_carriers.id"), nullable=False)
    service_code = Column(String(50), nullable=False)
    service_name = Column(String(255), nullable=False)
    service_description = Column(Text)
    
    # Delivery Specifications
    estimated_days_min = Column(Integer)
    estimated_days_max = Column(Integer)
    is_expedited = Column(Boolean, default=False)
    is_international = Column(Boolean, default=False)
    
    # Package Constraints
    max_weight_kg = Column(Numeric(10, 2))
    max_length_cm = Column(Numeric(10, 2))
    max_width_cm = Column(Numeric(10, 2))
    max_height_cm = Column(Numeric(10, 2))
    
    # Special Handling
    requires_signature = Column(Boolean, default=False)
    is_insured = Column(Boolean, default=False)
    has_delivery_confirmation = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)

    # Relationships
    carrier = relationship("ShippingCarrier", back_populates="services", foreign_keys=[carrier_id])
    shipping_rates = relationship("ShippingRate", back_populates="service", foreign_keys="ShippingRate.service_id")

# 3. Shipping Zones & Rates

class ShippingZone(Base):
    __tablename__ = "shipping_zones"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    zone_name = Column(String(255), nullable=False)
    zone_description = Column(Text)
    country_codes = Column(JSON)
    postal_code_ranges = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default="now()")

class ShippingRate(Base, TimestampMixin):
    __tablename__ = "shipping_rates"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    zone_id = Column(UUID(as_uuid=True), ForeignKey("shipping_zones.id"), nullable=False)
    carrier_id = Column(UUID(as_uuid=True), ForeignKey("shipping_carriers.id"), nullable=False)
    service_id = Column(UUID(as_uuid=True), ForeignKey("shipping_services.id"), nullable=False)
    fulfillment_center_id = Column(UUID(as_uuid=True), ForeignKey("fulfillment_centers.id"), nullable=False)
    
    # Rate Calculation
    rate_type = Column(String(50), default="flat")
    base_rate = Column(Numeric(10, 2), nullable=False)
    per_kg_rate = Column(Numeric(10, 2), default=0)
    per_item_rate = Column(Numeric(10, 2), default=0)
    free_shipping_threshold = Column(Numeric(10, 2))
    
    # Handling Fees
    handling_fee = Column(Numeric(10, 2), default=0)
    insurance_rate = Column(Numeric(10, 2), default=0)
    
    # Minimum/Maximum Charges
    minimum_charge = Column(Numeric(10, 2))
    maximum_charge = Column(Numeric(10, 2))
    
    # Applicability
    is_domestic = Column(Boolean, default=True)
    is_international = Column(Boolean, default=False)
    
    # Timing
    cutoff_time = Column(Time)
    processing_days = Column(Integer, default=1)
    
    is_active = Column(Boolean, default=True)
    valid_until = Column(DateTime(timezone=True))

    # Relationships
    zone = relationship("ShippingZone", foreign_keys=[zone_id])
    carrier = relationship("ShippingCarrier", back_populates="shipping_rates", foreign_keys=[carrier_id])
    service = relationship("ShippingService", back_populates="shipping_rates", foreign_keys=[service_id])
    fulfillment_center = relationship("FulfillmentCenter", back_populates="shipping_rates", foreign_keys=[fulfillment_center_id])