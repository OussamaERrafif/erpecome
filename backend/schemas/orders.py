from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr

from .base import BaseModelWithUUID, TimestampMixin
from .enums import OrderStatus, PaymentStatus, FulfillmentStatus, RouteStatus, InventorySource, FulfillmentItemStatus

# 7. Orders & Fulfillment

class OrderBase(BaseModel):
    client_id: UUID
    order_number: str = Field(..., max_length=50)
    order_status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    fulfillment_status: FulfillmentStatus = FulfillmentStatus.UNFULFILLED
    customer_email: EmailStr
    customer_phone: Optional[str] = Field(None, max_length=30)
    shipping_address_id: UUID
    billing_address_id: UUID
    subtotal_amount: Decimal = Field(..., ge=0)
    shipping_amount: Decimal = Field(default=0, ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)
    discount_amount: Decimal = Field(default=0, ge=0)
    total_amount: Decimal = Field(..., ge=0)
    amount_paid: Decimal = Field(default=0, ge=0)
    shipping_method: Optional[str] = Field(None, max_length=100)
    shipping_tracking_number: Optional[str] = Field(None, max_length=100)
    shipping_carrier: Optional[str] = Field(None, max_length=100)
    estimated_delivery: Optional[date] = None
    payment_method: Optional[str] = Field(None, max_length=50)
    payment_gateway: Optional[str] = Field(None, max_length=50)
    customer_notes: Optional[str] = None
    internal_notes: Optional[str] = None
    fraud_score: Decimal = Field(default=0, ge=0)
    is_flagged: bool = False

class OrderCreate(OrderBase):
    pass

class OrderUpdate(BaseModel):
    order_status: Optional[OrderStatus] = None
    payment_status: Optional[PaymentStatus] = None
    fulfillment_status: Optional[FulfillmentStatus] = None
    shipping_tracking_number: Optional[str] = Field(None, max_length=100)
    estimated_delivery: Optional[date] = None
    internal_notes: Optional[str] = None
    is_flagged: Optional[bool] = None

class Order(OrderBase, BaseModelWithUUID, TimestampMixin):
    order_date: datetime
    status_updated_at: datetime
    
    class Config:
        from_attributes = True

class OrderItemBase(BaseModel):
    order_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    product_name: str = Field(..., max_length=255)
    variant_attributes: Optional[Dict[str, Any]] = None
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)
    total_price: Decimal = Field(..., ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)
    quantity_shipped: int = Field(default=0, ge=0)
    quantity_returned: int = Field(default=0, ge=0)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemUpdate(BaseModel):
    quantity_shipped: Optional[int] = None
    quantity_returned: Optional[int] = None

class OrderItem(OrderItemBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class OrderFulfillmentBase(BaseModel):
    order_id: UUID
    location_id: UUID
    tracking_number: Optional[str] = Field(None, max_length=100)
    carrier: Optional[str] = Field(None, max_length=100)
    service_code: Optional[str] = Field(None, max_length=100)
    shipping_cost: Optional[Decimal] = None
    shipped_at: Optional[datetime] = None
    estimated_delivery: Optional[date] = None
    notes: Optional[str] = None

class OrderFulfillmentCreate(OrderFulfillmentBase):
    pass

class OrderFulfillmentUpdate(BaseModel):
    tracking_number: Optional[str] = Field(None, max_length=100)
    carrier: Optional[str] = Field(None, max_length=100)
    shipped_at: Optional[datetime] = None
    estimated_delivery: Optional[date] = None

class OrderFulfillment(OrderFulfillmentBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class FulfillmentItemBase(BaseModel):
    fulfillment_id: UUID
    order_item_id: UUID
    quantity: int = Field(..., gt=0)

class FulfillmentItemCreate(FulfillmentItemBase):
    pass

class FulfillmentItem(FulfillmentItemBase):
    class Config:
        from_attributes = True

# 4. Advanced Order Fulfillment (Routes)

class OrderFulfillmentRouteBase(BaseModel):
    order_id: UUID
    fulfillment_center_id: UUID
    shipping_rate_id: UUID
    
    # Route Status
    route_status: RouteStatus = RouteStatus.PENDING
    
    # Shipping Details
    estimated_ship_date: Optional[date] = None
    actual_ship_date: Optional[datetime] = None
    estimated_delivery_date: Optional[date] = None
    
    # Package Details
    package_count: int = 1
    total_weight_kg: Optional[Decimal] = None
    package_dimensions: Optional[Dict[str, Any]] = None
    
    # Cost Details
    shipping_cost: Optional[Decimal] = None
    insurance_cost: Decimal = Field(default=0, ge=0)
    handling_cost: Decimal = Field(default=0, ge=0)

class OrderFulfillmentRouteCreate(OrderFulfillmentRouteBase):
    pass

class OrderFulfillmentRouteUpdate(BaseModel):
    route_status: Optional[RouteStatus] = None
    actual_ship_date: Optional[datetime] = None
    estimated_delivery_date: Optional[date] = None
    package_count: Optional[int] = None
    total_weight_kg: Optional[Decimal] = None

class OrderFulfillmentRoute(OrderFulfillmentRouteBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class FulfillmentRouteItemBase(BaseModel):
    route_id: UUID
    order_item_id: UUID
    quantity_to_fulfill: int = Field(..., gt=0)
    quantity_fulfilled: int = Field(default=0, ge=0)
    location_code: Optional[str] = Field(None, max_length=100)
    
    # Inventory Source
    inventory_source: InventorySource = InventorySource.ON_HAND
    source_location_id: Optional[UUID] = None
    status: FulfillmentItemStatus = FulfillmentItemStatus.PENDING

class FulfillmentRouteItemCreate(FulfillmentRouteItemBase):
    pass

class FulfillmentRouteItemUpdate(BaseModel):
    quantity_fulfilled: Optional[int] = None
    location_code: Optional[str] = Field(None, max_length=100)
    status: Optional[FulfillmentItemStatus] = None

class FulfillmentRouteItem(FulfillmentRouteItemBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True