from sqlalchemy import Column, String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# 2. Addresses

class Address(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "addresses"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=False)
    address_type = Column(String(50), nullable=False)  # billing, shipping
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    company = Column(String(255))
    address_line_1 = Column(String(255), nullable=False)
    address_line_2 = Column(String(255))
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=False)
    country = Column(String(100), nullable=False)
    phone = Column(String(30))
    is_default = Column(Boolean, default=False, nullable=False)

    # Relationships
    client = relationship("Client", back_populates="addresses", foreign_keys=[client_id])
    orders_as_billing = relationship("Order", foreign_keys="Order.billing_address_id", back_populates="billing_address")
    orders_as_shipping = relationship("Order", foreign_keys="Order.shipping_address_id", back_populates="shipping_address")