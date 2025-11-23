from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Numeric, JSON, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, TimestampMixin

# 1. Fulfillment Centers & Warehouses

class FulfillmentCenter(Base, TimestampMixin):
    __tablename__ = "fulfillment_centers"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    center_code = Column(String(50), nullable=False, unique=True)
    center_name = Column(String(255), nullable=False)
    center_type = Column(String(50), nullable=False, default="warehouse")
    
    # Contact Information
    contact_name = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(30))
    
    # Address
    address_line1 = Column(String(255), nullable=False)
    address_line2 = Column(String(255))
    city = Column(String(100), nullable=False)
    state_province = Column(String(100))
    postal_code = Column(String(20))
    country_code = Column(String(2), nullable=False)
    
    # Operational Details
    timezone = Column(String(50), default="UTC")
    operating_hours = Column(JSON)
    processing_capacity = Column(Integer)
    is_active = Column(Boolean, default=True)
    is_primary = Column(Boolean, default=False)
    
    # Shipping Capabilities
    supported_carriers = Column(JSON)
    packaging_types = Column(JSON)
    max_weight_kg = Column(Numeric(10, 2))
    max_dimensions = Column(String(100))
    
    # Service Level Agreements
    same_day_cutoff_time = Column(Time)
    next_day_cutoff_time = Column(Time)
    processing_time_hours = Column(Integer, default=24)

    # Relationships
    shipping_rates = relationship("ShippingRate", back_populates="fulfillment_center", foreign_keys="ShippingRate.fulfillment_center_id")
    # warehouse_locations = relationship("WarehouseLocation", back_populates="fulfillment_center", foreign_keys="WarehouseLocation.fulfillment_center_id")  # WarehouseLocation model not yet defined