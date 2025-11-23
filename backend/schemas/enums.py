from enum import Enum

# Enums for various status types and categories

class SystemRole(str, Enum):
    """System-level roles that cannot be deleted"""
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    CUSTOMER = "customer"
    VENDOR = "vendor"
    STAFF = "staff"

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    BANNED = "banned"

class VerificationType(str, Enum):
    EMAIL = "email"
    PHONE = "phone"
    PASSWORD_RESET = "password_reset"
    ACCOUNT_ACTIVATION = "account_activation"

class AddressType(str, Enum):
    BILLING = "billing"
    SHIPPING = "shipping"
    BOTH = "both"

class AttributeType(str, Enum):
    TEXT = "text"
    NUMBER = "number"
    SELECT = "select"
    MULTISELECT = "multiselect"
    BOOLEAN = "boolean"

class ProductStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"

class TransactionType(str, Enum):
    PURCHASE = "purchase"
    SALE = "sale"
    RETURN = "return"
    ADJUSTMENT = "adjustment"
    DAMAGE = "damage"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"

class ReferenceType(str, Enum):
    ORDER = "order"
    PURCHASE_ORDER = "purchase_order"
    RETURN = "return"
    ADJUSTMENT = "adjustment"

class POStatus(str, Enum):
    DRAFT = "draft"
    ORDERED = "ordered"
    PARTIALLY_RECEIVED = "partially_received"
    RECEIVED = "received"
    CANCELLED = "cancelled"

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    READY_FOR_SHIPMENT = "ready_for_shipment"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    REFUNDED = "refunded"
    FAILED = "failed"

class FulfillmentStatus(str, Enum):
    UNFULFILLED = "unfulfilled"
    FULFILLED = "fulfilled"
    PARTIALLY_FULFILLED = "partially_fulfilled"

class PaymentProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class RefundReason(str, Enum):
    DUPLICATE = "duplicate"
    FRAUDULENT = "fraudulent"
    REQUESTED_BY_CUSTOMER = "requested_by_customer"
    DEFECTIVE_PRODUCT = "defective_product"

class ReturnStatus(str, Enum):
    REQUESTED = "requested"
    APPROVED = "approved"
    REJECTED = "rejected"
    RECEIVED = "received"
    PROCESSED = "processed"

class ReturnReason(str, Enum):
    DEFECTIVE = "defective"
    WRONG_ITEM = "wrong_item"
    SIZE_ISSUE = "size_issue"
    QUALITY_ISSUE = "quality_issue"
    CHANGED_MIND = "changed_mind"
    BETTER_PRICE = "better_price"
    UNWANTED_GIFT = "unwanted_gift"

class ReturnAction(str, Enum):
    REFUND = "refund"
    EXCHANGE = "exchange"
    STORE_CREDIT = "store_credit"

class ItemCondition(str, Enum):
    LIKE_NEW = "like_new"
    OPENED = "opened"
    DAMAGED = "damaged"
    DEFECTIVE = "defective"

class DiscountType(str, Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    FREE_SHIPPING = "free_shipping"

class AppliesTo(str, Enum):
    ALL_PRODUCTS = "all_products"
    SPECIFIC_PRODUCTS = "specific_products"
    SPECIFIC_CATEGORIES = "specific_categories"

class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class MediaType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"

class AuditAction(str, Enum):
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"

class DataType(str, Enum):
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"

# Fulfillment enums (from previous modularization)
class CenterType(str, Enum):
    WAREHOUSE = "warehouse"
    STORE = "store"
    DROPSHIP = "dropship"
    THIRD_PARTY = "3pl"

class CarrierType(str, Enum):
    PARCEL = "parcel"
    FREIGHT = "freight"
    LTL = "ltl"
    WHITE_GLOVE = "white_glove"

class IntegrationType(str, Enum):
    API = "api"
    MANUAL = "manual"
    THIRD_PARTY = "third_party"

class RateType(str, Enum):
    FLAT = "flat"
    WEIGHT_BASED = "weight_based"
    PRICE_BASED = "price_based"
    ITEM_BASED = "item_based"

class RouteStatus(str, Enum):
    PENDING = "pending"
    ALLOCATED = "allocated"
    PICKING = "picking"
    PACKING = "packing"
    READY_TO_SHIP = "ready_to_ship"
    SHIPPED = "shipped"

class InventorySource(str, Enum):
    ON_HAND = "on_hand"
    TRANSFER = "transfer"
    DROPSHIP = "dropship"

class FulfillmentItemStatus(str, Enum):
    PENDING = "pending"
    ALLOCATED = "allocated"
    PICKED = "picked"
    PACKED = "packed"
    SHIPPED = "shipped"

class ShipmentStatus(str, Enum):
    LABEL_CREATED = "label_created"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    EXCEPTION = "exception"

class StatusCategory(str, Enum):
    PRE_TRANSIT = "pre_transit"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    EXCEPTION = "exception"

class AttemptStatus(str, Enum):
    SUCCESSFUL = "successful"
    FAILED = "failed"
    RESCHEDULED = "rescheduled"

class FailureReason(str, Enum):
    NO_ONE_HOME = "no_one_home"
    BUSINESS_CLOSED = "business_closed"
    INCORRECT_ADDRESS = "incorrect_address"
    REFUSED = "refused"
    WEATHER = "weather"
    OTHER = "other"

class LocationType(str, Enum):
    SHELF = "shelf"
    BIN = "bin"
    PALLET = "pallet"
    BULK = "bulk"
    RECEIVING = "receiving"
    SHIPPING = "shipping"
    QUARANTINE = "quarantine"

class PickStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class PickItemStatus(str, Enum):
    PENDING = "pending"
    PICKED = "picked"
    SHORT = "short"
    DAMAGED = "damaged"

class ReturnMethod(str, Enum):
    SHIPPING = "shipping"
    IN_STORE = "in_store"
    PICKUP = "pickup"

class Condition(str, Enum):
    LIKE_NEW = "like_new"
    OPENED = "opened"
    USED = "used"
    DAMAGED = "damaged"
    DEFECTIVE = "defective"

class Disposition(str, Enum):
    RESTOCK = "restock"
    REFURBISH = "refurbish"
    LIQUIDATE = "liquidate"
    DESTROY = "destroy"
    RETURN_TO_SUPPLIER = "return_to_supplier"

class ExceptionType(str, Enum):
    STOCKOUT = "stockout"
    DAMAGED = "damaged"
    INCORRECT_SKU = "incorrect_sku"
    PICK_ERROR = "pick_error"
    PACK_ERROR = "pack_error"
    SHIP_ERROR = "ship_error"

class ExceptionSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class CoverageType(str, Enum):
    CARRIER = "carrier"
    THIRD_PARTY = "third_party"
    SELF_INSURED = "self_insured"

class ClaimType(str, Enum):
    LOST = "lost"
    DAMAGED = "damaged"
    DELAYED = "delayed"
    PILFERED = "pilfered"

class ClaimStatus(str, Enum):
    FILED = "filed"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    DENIED = "denied"
    PAID = "paid"

# Additional enums for comprehensive e-commerce system

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"

class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    APPLE_PAY = "apple_pay"
    GOOGLE_PAY = "google_pay"
    BANK_TRANSFER = "bank_transfer"
    CASH_ON_DELIVERY = "cash_on_delivery"
    STORE_CREDIT = "store_credit"
    GIFT_CARD = "gift_card"

class PaymentGateway(str, Enum):
    STRIPE = "stripe"
    PAYPAL = "paypal"
    AUTHORIZENET = "authorizenet"
    BRAINTREE = "braintree"
    ADYEN = "adyen"
    SQUARE = "square"

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"

class FulfillmentStatus(str, Enum):
    UNFULFILLED = "unfulfilled"
    PARTIALLY_FULFILLED = "partially_fulfilled"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"

class RouteStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class InventorySource(str, Enum):
    ON_HAND = "on_hand"
    BACKORDER = "backorder"
    PRE_ORDER = "pre_order"
    DROP_SHIP = "drop_ship"

class FulfillmentItemStatus(str, Enum):
    PENDING = "pending"
    PICKED = "picked"
    PACKED = "packed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PromotionType(str, Enum):
    PRODUCT_DISCOUNT = "product_discount"
    ORDER_DISCOUNT = "order_discount"
    SHIPPING_DISCOUNT = "shipping_discount"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    FREE_GIFT = "free_gift"

class CampaignStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class CouponStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    USED_UP = "used_up"

class RatingScale(str, Enum):
    ONE_STAR = "1"
    TWO_STARS = "2"
    THREE_STARS = "3"
    FOUR_STARS = "4"
    FIVE_STARS = "5"

class AuditResource(str, Enum):
    USER = "user"
    PRODUCT = "product"
    ORDER = "order"
    PAYMENT = "payment"
    INVENTORY = "inventory"
    REVIEW = "review"
    PROMOTION = "promotion"
    CAMPAIGN = "campaign"

class ReturnStatus(str, Enum):
    REQUESTED = "requested"
    APPROVED = "approved"
    REJECTED = "rejected"
    RECEIVED = "received"
    PROCESSED = "processed"
    CANCELLED = "cancelled"

class RefundStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ReturnReason(str, Enum):
    DEFECTIVE = "defective"
    WRONG_ITEM = "wrong_item"
    SIZE_ISSUE = "size_issue"
    COLOR_ISSUE = "color_issue"
    QUALITY_ISSUE = "quality_issue"
    CHANGED_MIND = "changed_mind"
    BETTER_PRICE = "better_price"
    UNWANTED_GIFT = "unwanted_gift"
    LATE_DELIVERY = "late_delivery"
    MISSING_PARTS = "missing_parts"

class ReturnCondition(str, Enum):
    LIKE_NEW = "like_new"
    OPENED = "opened"
    USED = "used"
    DAMAGED = "damaged"
    DEFECTIVE = "defective"