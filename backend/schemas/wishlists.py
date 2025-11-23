from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID, TimestampMixin

# 12. Wishlists

class WishlistBase(BaseModel):
    client_id: UUID
    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    is_public: bool = False
    is_default: bool = False

class WishlistCreate(WishlistBase):
    pass

class WishlistUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    is_public: Optional[bool] = None

class Wishlist(WishlistBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True

class WishlistItemBase(BaseModel):
    wishlist_id: UUID
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(default=1, gt=0)
    priority: int = Field(default=1, ge=1, le=5)
    notes: Optional[str] = None
    added_at: datetime

class WishlistItemCreate(WishlistItemBase):
    pass

class WishlistItemUpdate(BaseModel):
    quantity: Optional[int] = None
    priority: Optional[int] = None
    notes: Optional[str] = None

class WishlistItem(WishlistItemBase, BaseModelWithUUID):
    class Config:
        from_attributes = True

class WishlistShareBase(BaseModel):
    wishlist_id: UUID
    shared_with_user_id: UUID
    permission_level: str = Field(default="view", max_length=50)
    expires_at: Optional[datetime] = None

class WishlistShareCreate(WishlistShareBase):
    pass

class WishlistShareUpdate(BaseModel):
    permission_level: Optional[str] = None
    expires_at: Optional[datetime] = None

class WishlistShare(WishlistShareBase, BaseModelWithUUID, TimestampMixin):
    class Config:
        from_attributes = True