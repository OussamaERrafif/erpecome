from sqlalchemy import Column, String, Boolean, Integer, Text, ForeignKey, DECIMAL, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin

# 3. Products & Catalog

class Category(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "categories"

    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    image_url = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)
    sort_order = Column(Integer, default=0)

    # Relationships
    parent = relationship("Category", remote_side="Category.id", back_populates="children", foreign_keys=[parent_id])
    children = relationship("Category", back_populates="parent", foreign_keys="Category.parent_id")
    products = relationship("Product", back_populates="category", foreign_keys="Product.category_id")

class Product(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "products"

    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    sku = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    short_description = Column(String(500))
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    brand = Column(String(255))
    price = Column(DECIMAL(10, 2), nullable=False)
    compare_at_price = Column(DECIMAL(10, 2))
    cost_price = Column(DECIMAL(10, 2))
    track_inventory = Column(Boolean, default=True, nullable=False)
    inventory_quantity = Column(Integer, default=0)
    low_stock_threshold = Column(Integer, default=10)
    weight = Column(DECIMAL(8, 3))
    weight_unit = Column(String(10), default="kg")
    requires_shipping = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)
    tags = Column(JSON)
    product_metadata = Column(JSON)
    seo_title = Column(String(255))
    seo_description = Column(String(500))

    # Relationships
    category = relationship("Category", back_populates="products", foreign_keys=[category_id])
    variants = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan", foreign_keys="ProductVariant.product_id")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan", foreign_keys="ProductImage.product_id")
    reviews = relationship("Review", back_populates="product", foreign_keys="Review.product_id")
    order_items = relationship("OrderItem", back_populates="product", foreign_keys="OrderItem.product_id")
    cart_items = relationship("CartItem", back_populates="product", foreign_keys="CartItem.product_id")
    wishlist_items = relationship("WishlistItem", back_populates="product", foreign_keys="WishlistItem.product_id")
    inventory_transactions = relationship("InventoryTransaction", back_populates="product", foreign_keys="InventoryTransaction.product_id")

class ProductVariant(Base, BaseModelWithUUID, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "product_variants"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    sku = Column(String(100), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(DECIMAL(10, 2))
    compare_at_price = Column(DECIMAL(10, 2))
    cost_price = Column(DECIMAL(10, 2))
    inventory_quantity = Column(Integer, default=0)
    weight = Column(DECIMAL(8, 3))
    attributes = Column(JSON)  # {"color": "red", "size": "M"}
    position = Column(Integer, default=0)
    is_default = Column(Boolean, default=False, nullable=False)

    # Relationships
    product = relationship("Product", back_populates="variants", foreign_keys=[product_id])
    images = relationship("ProductVariantImage", back_populates="variant", cascade="all, delete-orphan", foreign_keys="ProductVariantImage.variant_id")
    order_items = relationship("OrderItem", back_populates="variant", foreign_keys="OrderItem.variant_id")
    cart_items = relationship("CartItem", back_populates="variant", foreign_keys="CartItem.variant_id")
    wishlist_items = relationship("WishlistItem", back_populates="variant", foreign_keys="WishlistItem.variant_id")
    inventory_transactions = relationship("InventoryTransaction", back_populates="variant", foreign_keys="InventoryTransaction.variant_id")

class ProductImage(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "product_images"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"))
    url = Column(String(500), nullable=False)
    alt_text = Column(String(255))
    position = Column(Integer, default=0)
    is_primary = Column(Boolean, default=False, nullable=False)

    # Relationships
    product = relationship("Product", back_populates="images", foreign_keys=[product_id])

class ProductVariantImage(Base, BaseModelWithUUID, TimestampMixin):
    __tablename__ = "product_variant_images"

    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    url = Column(String(500), nullable=False)
    alt_text = Column(String(255))
    position = Column(Integer, default=0)

    # Relationships
    variant = relationship("ProductVariant", back_populates="images", foreign_keys=[variant_id])