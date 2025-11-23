from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 8. Payments

class Payment(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "payments"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    payment_method = Column(String(50), nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    gateway_transaction_id = Column(String(255))
    gateway_response = Column(JSON)
    status = Column(String(50), nullable=False)
    failure_reason = Column(Text)
    refunded_amount = Column(DECIMAL(10, 2), default=0)
    processing_fee = Column(DECIMAL(10, 2), default=0)
    processed_at = Column(DateTime(timezone=True))

    # Relationships
    order = relationship("Order", back_populates="payments", foreign_keys=[order_id])
    refunds = relationship("PaymentRefund", back_populates="payment", cascade="all, delete-orphan", foreign_keys="PaymentRefund.payment_id")
    transactions = relationship("PaymentTransaction", back_populates="payment", cascade="all, delete-orphan", foreign_keys="PaymentTransaction.payment_id")

class PaymentRefund(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "payment_refunds"

    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    reason = Column(Text)
    gateway_refund_id = Column(String(255))
    gateway_response = Column(JSON)
    status = Column(String(50), nullable=False)
    failure_reason = Column(Text)
    processed_at = Column(DateTime(timezone=True))

    # Relationships
    payment = relationship("Payment", back_populates="refunds", foreign_keys=[payment_id])

class PaymentTransaction(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "payment_transactions"

    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id"))
    refund_id = Column(UUID(as_uuid=True), ForeignKey("payment_refunds.id"))
    transaction_type = Column(String(50), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    gateway_transaction_id = Column(String(255), nullable=False)
    gateway_response = Column(JSON)
    status = Column(String(50), nullable=False)
    description = Column(Text)

    # Relationships
    payment = relationship("Payment", back_populates="transactions", foreign_keys=[payment_id])
    refund = relationship("PaymentRefund", back_populates="transactions", foreign_keys=[refund_id])

class PaymentMethod(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "payment_methods"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    payment_method_type = Column(String(50), nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    # Card details (if applicable)
    card_last_four = Column(String(4))
    card_brand = Column(String(50))
    card_expiry_month = Column(Integer)
    card_expiry_year = Column(Integer)

    # PayPal/Bank details (if applicable)
    paypal_email = Column(String(255))
    bank_account_last_four = Column(String(4))
    bank_routing_number = Column(String(50))

    # Gateway specific
    gateway_customer_id = Column(String(255))
    gateway_payment_method_id = Column(String(255))

    # Relationships
    user = relationship("User", back_populates="payment_methods", foreign_keys=[user_id])

# Add back reference
PaymentRefund.transactions = relationship("PaymentTransaction", back_populates="refund", foreign_keys="PaymentTransaction.refund_id")