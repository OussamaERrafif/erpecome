from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Time, Numeric, JSON, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, TimestampMixin

# 5. Package & Shipment Management

class Shipment(Base, TimestampMixin):
    __tablename__ = "shipments"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    route_id = Column(UUID(as_uuid=True), ForeignKey("order_fulfillment_routes.id"), nullable=False)
    shipment_number = Column(String(100), nullable=False, unique=True)
    
    # Carrier Information
    carrier_id = Column(UUID(as_uuid=True), ForeignKey("shipping_carriers.id"), nullable=False)
    service_id = Column(UUID(as_uuid=True), ForeignKey("shipping_services.id"), nullable=False)
    tracking_number = Column(String(100))
    
    # Package Details
    package_weight_kg = Column(Numeric(10, 2))
    package_length_cm = Column(Numeric(10, 2))
    package_width_cm = Column(Numeric(10, 2))
    package_height_cm = Column(Numeric(10, 2))
    packaging_type = Column(String(100))
    
    # Shipping Labels
    label_url = Column(String(500))
    commercial_invoice_url = Column(String(500))
    
    # Status Tracking
    shipment_status = Column(String(50), default="label_created")
    shipped_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    
    # Customs (International)
    customs_value = Column(Numeric(10, 2))
    customs_description = Column(String(255))
    hs_code = Column(String(100))

    # Relationships
    carrier = relationship("ShippingCarrier", foreign_keys=[carrier_id])
    service = relationship("ShippingService", foreign_keys=[service_id])
    route = relationship("OrderFulfillmentRoute", back_populates="shipments", foreign_keys=[route_id])
    tracking_events = relationship("TrackingEvent", back_populates="shipment", foreign_keys="TrackingEvent.shipment_id")
    delivery_attempts = relationship("DeliveryAttempt", back_populates="shipment", foreign_keys="DeliveryAttempt.shipment_id")
    packages = relationship("ShipmentPackage", back_populates="shipment", foreign_keys="ShipmentPackage.shipment_id")

class ShipmentPackage(Base):
    __tablename__ = "shipment_packages"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    shipment_id = Column(UUID(as_uuid=True), ForeignKey("shipments.id"), nullable=False)
    package_number = Column(Integer, default=1)
    tracking_number = Column(String(100))
    
    # Dimensions
    weight_kg = Column(Numeric(10, 2))
    length_cm = Column(Numeric(10, 2))
    width_cm = Column(Numeric(10, 2))
    height_cm = Column(Numeric(10, 2))
    label_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default="now()")

    # Relationships
    shipment = relationship("Shipment", back_populates="packages", foreign_keys=[shipment_id])

class PackageItem(Base):
    __tablename__ = "package_items"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    package_id = Column(UUID(as_uuid=True), ForeignKey("shipment_packages.id"), nullable=False)
    fulfillment_item_id = Column(UUID(as_uuid=True), ForeignKey("fulfillment_items.id"), nullable=False)
    quantity = Column(Integer, nullable=False)

# 6. Tracking & Delivery Management

class TrackingEvent(Base):
    __tablename__ = "tracking_events"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    shipment_id = Column(UUID(as_uuid=True), ForeignKey("shipments.id"), nullable=False)
    event_date = Column(DateTime(timezone=True), nullable=False)
    event_timezone = Column(String(50), default="UTC")
    
    # Event Details
    event_code = Column(String(100))
    event_description = Column(String(255))
    event_location = Column(String(255))
    event_city = Column(String(100))
    event_state = Column(String(100))
    event_postal_code = Column(String(20))
    event_country = Column(String(2))
    
    # Status Impact
    status_category = Column(String(50), default="in_transit")
    is_exception = Column(Boolean, default=False)
    exception_description = Column(Text)
    
    # Additional Data
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    carrier_metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default="now()")

    # Relationships
    shipment = relationship("Shipment", back_populates="tracking_events", foreign_keys=[shipment_id])

class DeliveryAttempt(Base):
    __tablename__ = "delivery_attempts"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    shipment_id = Column(UUID(as_uuid=True), ForeignKey("shipments.id"), nullable=False)
    attempt_number = Column(Integer, default=1)
    attempt_date = Column(Date, nullable=False)
    attempt_time = Column(Time)
    attempt_status = Column(String(50), default="failed")
    
    # Failure Reasons
    failure_reason = Column(String(50))
    failure_notes = Column(Text)
    
    # Reschedule Information
    rescheduled_date = Column(Date)
    rescheduled_notes = Column(Text)
    
    # Driver Information
    driver_name = Column(String(255))
    driver_notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default="now()")

    # Relationships
    shipment = relationship("Shipment", back_populates="delivery_attempts", foreign_keys=[shipment_id])