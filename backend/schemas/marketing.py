from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin
from .enums import PromotionType, DiscountType, CampaignStatus, CouponStatus

# 10. Marketing & Promotions

class PromotionBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    promotion_type: PromotionType
    discount_type: DiscountType
    discount_value: Decimal = Field(..., ge=0)
    minimum_order_amount: Optional[Decimal] = None
    maximum_discount_amount: Optional[Decimal] = None
    usage_limit: Optional[int] = None
    usage_count: int = Field(default=0, ge=0)
    is_active: bool = True
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    applicable_categories: Optional[List[UUID]] = None
    applicable_products: Optional[List[UUID]] = None
    applicable_users: Optional[List[UUID]] = None
    conditions: Optional[Dict[str, Any]] = None

class PromotionCreate(PromotionBase):
    pass

class PromotionUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    discount_value: Optional[Decimal] = None
    minimum_order_amount: Optional[Decimal] = None
    maximum_discount_amount: Optional[Decimal] = None
    usage_limit: Optional[int] = None
    is_active: Optional[bool] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    applicable_categories: Optional[List[UUID]] = None
    applicable_products: Optional[List[UUID]] = None
    applicable_users: Optional[List[UUID]] = None
    conditions: Optional[Dict[str, Any]] = None

class Promotion(PromotionBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class CouponBase(BaseModel):
    code: str = Field(..., max_length=50, min_length=3)
    promotion_id: UUID
    status: CouponStatus = CouponStatus.ACTIVE
    usage_limit: Optional[int] = None
    usage_count: int = Field(default=0, ge=0)
    expires_at: Optional[datetime] = None
    is_single_use: bool = False

class CouponCreate(CouponBase):
    pass

class CouponUpdate(BaseModel):
    status: Optional[CouponStatus] = None
    usage_limit: Optional[int] = None
    expires_at: Optional[datetime] = None

class Coupon(CouponBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class CampaignBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    status: CampaignStatus = CampaignStatus.DRAFT
    budget: Optional[Decimal] = None
    spent_amount: Decimal = Field(default=0, ge=0)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    target_audience: Optional[Dict[str, Any]] = None
    goals: Optional[Dict[str, Any]] = None
    channels: Optional[List[str]] = None

class CampaignCreate(CampaignBase):
    pass

class CampaignUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    status: Optional[CampaignStatus] = None
    budget: Optional[Decimal] = None
    spent_amount: Optional[Decimal] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    target_audience: Optional[Dict[str, Any]] = None
    goals: Optional[Dict[str, Any]] = None
    channels: Optional[List[str]] = None

class Campaign(CampaignBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class EmailCampaignBase(BaseModel):
    campaign_id: UUID
    subject: str = Field(..., max_length=255)
    content: str
    sender_email: str = Field(..., max_length=255)
    sender_name: str = Field(..., max_length=255)
    recipient_list: List[str]
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    opened_count: int = Field(default=0, ge=0)
    clicked_count: int = Field(default=0, ge=0)
    bounced_count: int = Field(default=0, ge=0)

class EmailCampaignCreate(EmailCampaignBase):
    pass

class EmailCampaignUpdate(BaseModel):
    subject: Optional[str] = Field(None, max_length=255)
    content: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None

class EmailCampaign(EmailCampaignBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True