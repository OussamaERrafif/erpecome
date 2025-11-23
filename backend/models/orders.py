from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, Date, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 7. Orders & Fulfillment

class Order(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "orders"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    order_number = Column(String(50), unique=True, nullable=False)
    order_status = Column(String(50), nullable=False)
    payment_status = Column(String(50), nullable=False)
    fulfillment_status = Column(String(50), nullable=False)
    customer_email = Column(String(255), nullable=False)
    customer_phone = Column(String(30))
    shipping_address_id = Column(UUID(as_uuid=True), ForeignKey("addresses.id"))
    billing_address_id = Column(UUID(as_uuid=True), ForeignKey("addresses.id"))
    subtotal_amount = Column(DECIMAL(10, 2), nullable=False)
    shipping_amount = Column(DECIMAL(10, 2), default=0)
    tax_amount = Column(DECIMAL(10, 2), default=0)
    discount_amount = Column(DECIMAL(10, 2), default=0)
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    amount_paid = Column(DECIMAL(10, 2), default=0)
    shipping_method = Column(String(100))
    shipping_tracking_number = Column(String(100))
    shipping_carrier = Column(String(100))
    estimated_delivery = Column(Date)
    payment_method = Column(String(50))
    payment_gateway = Column(String(50))
    customer_notes = Column(Text)
    internal_notes = Column(Text)
    fraud_score = Column(DECIMAL(5, 2), default=0)
    is_flagged = Column(Boolean, default=False)
    order_date = Column(DateTime(timezone=True), nullable=False)
    status_updated_at = Column(DateTime(timezone=True), nullable=False)

    # Relationships
    client = relationship("Client", back_populates="orders", foreign_keys=[client_id])
    shipping_address = relationship("Address", foreign_keys=[shipping_address_id], back_populates="orders_as_shipping")
    billing_address = relationship("Address", foreign_keys=[billing_address_id], back_populates="orders_as_billing")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan", foreign_keys="OrderItem.order_id")
    fulfillments = relationship("OrderFulfillment", back_populates="order", cascade="all, delete-orphan", foreign_keys="OrderFulfillment.order_id")
    routes = relationship("OrderFulfillmentRoute", back_populates="order", cascade="all, delete-orphan", foreign_keys="OrderFulfillmentRoute.order_id")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan", foreign_keys="Payment.order_id")
    returns = relationship("Return", back_populates="order", cascade="all, delete-orphan", foreign_keys="Return.order_id")

class OrderItem(Base, BaseModelWithUUID):
    __tablename__ = "order_items"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"))
    product_name = Column(String(255), nullable=False)
    variant_attributes = Column(JSON)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    total_price = Column(DECIMAL(10, 2), nullable=False)
    tax_amount = Column(DECIMAL(10, 2), default=0)
    quantity_shipped = Column(Integer, default=0)
    quantity_returned = Column(Integer, default=0)

    # Relationships
    order = relationship("Order", back_populates="items", foreign_keys=[order_id])
    product = relationship("Product", back_populates="order_items", foreign_keys=[product_id])
    variant = relationship("ProductVariant", back_populates="order_items", foreign_keys=[variant_id])
    fulfillment_items = relationship("FulfillmentItem", back_populates="order_item", foreign_keys="FulfillmentItem.order_item_id")
    route_items = relationship("FulfillmentRouteItem", back_populates="order_item", foreign_keys="FulfillmentRouteItem.order_item_id")

class OrderFulfillment(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "order_fulfillments"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("stock_locations.id"))
    tracking_number = Column(String(100))
    carrier = Column(String(100))
    service_code = Column(String(100))
    shipping_cost = Column(DECIMAL(10, 2))
    shipped_at = Column(DateTime(timezone=True))
    estimated_delivery = Column(Date)
    notes = Column(Text)

    # Relationships
    order = relationship("Order", back_populates="fulfillments", foreign_keys=[order_id])
    items = relationship("FulfillmentItem", back_populates="fulfillment", cascade="all, delete-orphan", foreign_keys="FulfillmentItem.fulfillment_id")

class FulfillmentItem(Base, BaseModelWithUUID):
    __tablename__ = "fulfillment_items"

    fulfillment_id = Column(UUID(as_uuid=True), ForeignKey("order_fulfillments.id"), nullable=False)
    order_item_id = Column(UUID(as_uuid=True), ForeignKey("order_items.id"), nullable=False)
    quantity = Column(Integer, nullable=False)

# 4. Advanced Order Fulfillment (Routes)

class OrderFulfillmentRoute(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "order_fulfillment_routes"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    fulfillment_center_id = Column(UUID(as_uuid=True), ForeignKey("fulfillment_centers.id"), nullable=False)
    shipping_rate_id = Column(UUID(as_uuid=True), ForeignKey("shipping_rates.id"), nullable=False)

    # Route Status
    route_status = Column(String(50), nullable=False)

    # Shipping Details
    estimated_ship_date = Column(Date)
    actual_ship_date = Column(DateTime(timezone=True))
    estimated_delivery_date = Column(Date)

    # Package Details
    package_count = Column(Integer, default=1)
    total_weight_kg = Column(DECIMAL(8, 3))
    package_dimensions = Column(JSON)

    # Cost Details
    shipping_cost = Column(DECIMAL(10, 2))
    insurance_cost = Column(DECIMAL(10, 2), default=0)
    handling_cost = Column(DECIMAL(10, 2), default=0)

    # Relationships
    order = relationship("Order", back_populates="routes", foreign_keys=[order_id])
    fulfillment_center = relationship("FulfillmentCenter", foreign_keys=[fulfillment_center_id])
    shipping_rate = relationship("ShippingRate", foreign_keys=[shipping_rate_id])
    items = relationship("FulfillmentRouteItem", back_populates="route", cascade="all, delete-orphan", foreign_keys="FulfillmentRouteItem.route_id")
    shipments = relationship("Shipment", back_populates="route", foreign_keys="Shipment.route_id")

class FulfillmentRouteItem(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "fulfillment_route_items"

    route_id = Column(UUID(as_uuid=True), ForeignKey("order_fulfillment_routes.id"), nullable=False)
    order_item_id = Column(UUID(as_uuid=True), ForeignKey("order_items.id"), nullable=False)
    quantity_to_fulfill = Column(Integer, nullable=False)
    quantity_fulfilled = Column(Integer, default=0)
    location_code = Column(String(100))

    # Inventory Source
    inventory_source = Column(String(50), nullable=False)
    source_location_id = Column(UUID(as_uuid=True))
    status = Column(String(50), nullable=False)

    # Relationships
    route = relationship("OrderFulfillmentRoute", back_populates="items", foreign_keys=[route_id])

# Add back references
FulfillmentItem.fulfillment = relationship("OrderFulfillment", back_populates="items", foreign_keys="FulfillmentItem.fulfillment_id")
FulfillmentItem.order_item = relationship("OrderItem", back_populates="fulfillment_items", foreign_keys="FulfillmentItem.order_item_id")
FulfillmentRouteItem.order_item = relationship("OrderItem", back_populates="route_items", foreign_keys="FulfillmentRouteItem.order_item_id")