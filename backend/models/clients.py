from sqlalchemy import Column, String, Boolean, DateTime, Date, Text, JSON, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# Client Model (Customer-facing)

class Client(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "clients"

    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(30))
    date_of_birth = Column(Date)
    gender = Column(String(20))
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    email_verified_at = Column(DateTime(timezone=True))
    phone_verified = Column(Boolean, default=False, nullable=False)
    phone_verified_at = Column(DateTime(timezone=True))
    
    # Profile
    profile_image_url = Column(String(500))
    avatar_url = Column(String(500))
    timezone = Column(String(50), default="UTC")
    locale = Column(String(10), default="en-US")
    
    # Login tracking
    last_login_at = Column(DateTime(timezone=True))
    last_login_ip = Column(String(45))
    login_attempts = Column(Integer, default=0)
    account_locked_until = Column(DateTime(timezone=True))
    
    # Preferences
    preferences = Column(JSON)  # Store client preferences
    communication_preferences = Column(JSON)  # Email, SMS preferences
    
    # Marketing
    newsletter_subscribed = Column(Boolean, default=False)
    marketing_consent = Column(Boolean, default=False)
    
    # Relationships
    addresses = relationship("Address", back_populates="client", cascade="all, delete-orphan", foreign_keys="Address.client_id")
    orders = relationship("Order", back_populates="client", foreign_keys="Order.client_id")
    reviews = relationship("Review", back_populates="client", foreign_keys="Review.client_id")
    wishlists = relationship("Wishlist", back_populates="client", cascade="all, delete-orphan", foreign_keys="Wishlist.client_id")
    cart = relationship("Cart", back_populates="client", uselist=False, cascade="all, delete-orphan", foreign_keys="Cart.client_id")
    returns = relationship("Return", back_populates="client", foreign_keys="Return.client_id")


class ClientVerification(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "client_verifications"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    verification_type = Column(String(50), nullable=False)  # email, phone, etc.
    verification_code = Column(String(10), nullable=False)
    token_hash = Column(String(255))
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    
    # Relationship
    client = relationship("Client", foreign_keys=[client_id])


class ClientSession(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "client_sessions"

    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    session_token = Column(String(255), unique=True, nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationship
    client = relationship("Client", foreign_keys=[client_id])
