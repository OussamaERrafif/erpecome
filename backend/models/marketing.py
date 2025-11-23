from sqlalchemy import Column, String, Integer, ForeignKey, DECIMAL, DateTime, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin

# 10. Marketing & Promotions

class Promotion(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "promotions"

    name = Column(String(255), nullable=False)
    description = Column(Text)
    promotion_type = Column(String(50), nullable=False)
    discount_type = Column(String(50), nullable=False)
    discount_value = Column(DECIMAL(10, 2), nullable=False)
    minimum_order_amount = Column(DECIMAL(10, 2))
    maximum_discount_amount = Column(DECIMAL(10, 2))
    usage_limit = Column(Integer)
    usage_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, nullable=False)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    applicable_categories = Column(JSON)
    applicable_products = Column(JSON)
    applicable_users = Column(JSON)
    conditions = Column(JSON)

class Coupon(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "coupons"

    code = Column(String(50), unique=True, nullable=False)
    promotion_id = Column(UUID(as_uuid=True), ForeignKey("promotions.id"), nullable=False)
    status = Column(String(50), nullable=False)
    usage_limit = Column(Integer)
    usage_count = Column(Integer, default=0)
    expires_at = Column(DateTime(timezone=True))
    is_single_use = Column(Boolean, default=False, nullable=False)

class Campaign(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "campaigns"

    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), nullable=False)
    budget = Column(DECIMAL(10, 2))
    spent_amount = Column(DECIMAL(10, 2), default=0)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    target_audience = Column(JSON)
    goals = Column(JSON)
    channels = Column(JSON)

class EmailCampaign(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "email_campaigns"

    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False)
    subject = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    sender_email = Column(String(255), nullable=False)
    sender_name = Column(String(255), nullable=False)
    recipient_list = Column(JSON, nullable=False)
    scheduled_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    opened_count = Column(Integer, default=0)
    clicked_count = Column(Integer, default=0)
    bounced_count = Column(Integer, default=0)