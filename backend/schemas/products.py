from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin, SoftDeleteMixin
from .enums import ProductStatus, AttributeType, MediaType

# 3. Product Catalog

class CategoryBase(BaseModel):
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    image_url: Optional[str] = Field(None, max_length=500)
    sort_order: int = 0
    is_active: bool = True

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    slug: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    image_url: Optional[str] = Field(None, max_length=500)
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class Category(CategoryBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    class Config:
        from_attributes = True

class ProductAttributeBase(BaseModel):
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    type: AttributeType = AttributeType.SELECT
    is_required: bool = False
    sort_order: int = 0

class ProductAttributeCreate(ProductAttributeBase):
    pass

class ProductAttributeUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    code: Optional[str] = Field(None, max_length=50)
    type: Optional[AttributeType] = None
    is_required: Optional[bool] = None
    sort_order: Optional[int] = None

class ProductAttribute(ProductAttributeBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class AttributeValueBase(BaseModel):
    attribute_id: UUID
    value_text: str = Field(..., max_length=255)
    sort_order: int = 0

class AttributeValueCreate(AttributeValueBase):
    pass

class AttributeValueUpdate(BaseModel):
    value_text: Optional[str] = Field(None, max_length=255)
    sort_order: Optional[int] = None

class AttributeValue(AttributeValueBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: Optional[str] = None
    short_description: Optional[str] = None
    category_id: UUID
    price: Decimal = Field(..., ge=0)
    compare_at_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    track_inventory: bool = True
    inventory_quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = 10
    sku: str = Field(..., max_length=100)
    weight: Optional[Decimal] = None
    weight_unit: str = "kg"
    requires_shipping: bool = True
    is_active: bool = True
    is_featured: bool = False
    tags: Optional[Dict[str, Any]] = None
    product_metadata: Optional[Dict[str, Any]] = None
    seo_title: Optional[str] = Field(None, max_length=255)
    seo_description: Optional[str] = Field(None, max_length=500)

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[Decimal] = None
    compare_at_price: Optional[Decimal] = None
    inventory_quantity: Optional[int] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None

class Product(ProductBase, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    brand: Optional[str] = None
    
    class Config:
        from_attributes = True

class ProductVariantBase(BaseModel):
    product_id: UUID
    sku: str = Field(..., max_length=100)
    price: Optional[Decimal] = None
    compare_at_price: Optional[Decimal] = None
    inventory_quantity: int = Field(default=0, ge=0)
    track_inventory: bool = True
    weight_kg: Optional[Decimal] = None
    sort_order: int = 0
    is_default: bool = False

class ProductVariantCreate(ProductVariantBase):
    pass

class ProductVariantUpdate(BaseModel):
    price: Optional[Decimal] = None
    compare_at_price: Optional[Decimal] = None
    inventory_quantity: Optional[int] = None
    track_inventory: Optional[bool] = None
    sort_order: Optional[int] = None
    is_default: Optional[bool] = None

class ProductVariant(ProductVariantBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class VariantAttributeBase(BaseModel):
    variant_id: UUID
    attribute_id: UUID
    value_id: UUID

class VariantAttributeCreate(VariantAttributeBase):
    pass

class VariantAttribute(VariantAttributeBase):
    class Config:
        from_attributes = True

class ProductMediaBase(BaseModel):
    product_id: UUID
    variant_id: Optional[UUID] = None
    media_type: MediaType = MediaType.IMAGE
    media_url: str = Field(..., max_length=500)
    thumbnail_url: Optional[str] = Field(None, max_length=500)
    alt_text: Optional[str] = Field(None, max_length=255)
    display_order: int = 0
    is_primary: bool = False
    file_size: Optional[int] = None
    mime_type: Optional[str] = Field(None, max_length=100)

class ProductMediaCreate(ProductMediaBase):
    pass

class ProductMediaUpdate(BaseModel):
    alt_text: Optional[str] = Field(None, max_length=255)
    display_order: Optional[int] = None
    is_primary: Optional[bool] = None

class ProductMedia(ProductMediaBase, BaseModelWithUUID):
    created_at: datetime
    
    class Config:
        from_attributes = True