# Entity Relationship Diagram

## Core Entity Relationships

```
┌─────────────┐
│   Client    │
│ (Customer)  │
└──────┬──────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  ▼
┌─────────────┐    ┌─────────────┐
│  Addresses  │    │    Cart     │
└─────────────┘    └──────┬──────┘
                          │
       ┌──────────────────┼──────────────────┐
       │                  │                  │
       ▼                  ▼                  ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Orders    │    │  Wishlists  │    │   Reviews   │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       ▼                  ▼                  │
┌─────────────┐    ┌─────────────┐          │
│ OrderItems  │    │WishlistItems│          │
└──────┬──────┘    └──────┬──────┘          │
       │                  │                  │
       │                  └──────────────────┤
       │                                     │
       │            ┌────────────────────────┘
       │            │
       ▼            ▼
    ┌────────────────────┐
    │     Products       │
    │  & ProductVariants │
    └─────────┬──────────┘
              │
              ├──────────────────┐
              │                  │
              ▼                  ▼
       ┌─────────────┐    ┌─────────────┐
       │  Categories │    │   Images    │
       └─────────────┘    └─────────────┘
              │
              │ (self-ref)
              ▼
       ┌─────────────┐
       │   Parent    │
       │  Category   │
       └─────────────┘
```

## Order Fulfillment Flow

```
┌─────────────┐
│    Order    │
└──────┬──────┘
       │
       ├────────────────────────────┐
       │                            │
       ▼                            ▼
┌──────────────────┐      ┌──────────────────┐
│   OrderItems     │      │ OrderFulfillment │
└────────┬─────────┘      └────────┬─────────┘
         │                         │
         │                         ▼
         │               ┌──────────────────┐
         │               │ FulfillmentItems │
         │               └────────┬─────────┘
         │                        │
         └────────────────────────┘
```

## Inventory & Stock Management

```
┌────────────────┐
│    Products    │
│  & Variants    │
└────────┬───────┘
         │
         │
         ▼
┌────────────────────────┐
│ InventoryTransactions  │
└────────┬───────────────┘
         │
         ▼
┌────────────────────────┐
│    StockLocations      │
└────────────────────────┘
```

## Review System

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  │
┌─────────────┐           │
│   Product   │           │
└──────┬──────┘           │
       │                  │
       │      ┌───────────┘
       │      │
       ▼      ▼
    ┌────────────────┐
    │    Reviews     │
    └────────┬───────┘
             │
             ├─────────────────────┐
             │                     │
             ▼                     ▼
      ┌─────────────┐      ┌─────────────┐
      │  Responses  │      │    Votes    │
      └─────────────┘      └─────────────┘
           │  ▲                  │  ▲
           │  │                  │  │
           │  └──────────────────┘  │
           │                        │
           └─(Client or User)───────┘
```

## Returns & Refunds Flow

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    Order    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Return    │
└──────┬──────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  ▼
┌─────────────┐    ┌─────────────┐
│ReturnItems  │    │   Refund    │
└─────────────┘    └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │   Payment   │
                   └─────────────┘
```

## User & Role Management

```
┌─────────────┐
│    User     │
│  (Admin)    │
└──────┬──────┘
       │
       │ (many-to-many)
       ▼
┌─────────────┐
│    Roles    │
└──────┬──────┘
       │
       │ (many-to-many)
       ▼
┌─────────────┐
│ Permissions │
└─────────────┘
```

## Shipping & Fulfillment

```
┌──────────────────────┐
│  FulfillmentCenter   │
└──────────┬───────────┘
           │
           ├────────────────────┐
           │                    │
           ▼                    ▼
    ┌─────────────┐      ┌─────────────┐
    │ShippingRate │      │  Shipment   │
    └─────────────┘      └──────┬──────┘
           │                    │
           │                    ├────────────┐
           │                    │            │
           ▼                    ▼            ▼
    ┌─────────────┐      ┌─────────────┐   │
    │  Shipping   │      │  Tracking   │   │
    │   Service   │      │   Events    │   │
    └─────────────┘      └─────────────┘   │
           ▲                                │
           │                                ▼
    ┌─────────────┐              ┌──────────────────┐
    │  Shipping   │              │ DeliveryAttempts │
    │   Carrier   │              └──────────────────┘
    └─────────────┘
```

## Key Relationship Types

### One-to-Many (→)
- Client → Orders
- Client → Addresses
- Client → Reviews
- Order → OrderItems
- Product → ProductVariants
- Category → Products

### Many-to-Many (⟷)
- User ⟷ Roles
- Roles ⟷ Permissions

### One-to-One (═)
- Client ═ Cart
- Return ═ Refund

### Self-Referential (↻)
- Category ↻ Parent Category

## Foreign Key Conventions

1. **Client-facing entities** use `client_id` (FK to clients table)
   - Orders, Returns, Reviews, Cart, Wishlists, Addresses

2. **Admin-facing entities** use `user_id` (FK to users table)
   - AuditLogs, SecurityEvents, ReviewModeration

3. **Mixed entities** support both (optional):
   - ReviewResponse (client_id OR user_id)
   - ReviewVote (client_id OR user_id)

## Cascade Behaviors

### CASCADE DELETE
- Client → Cart (when client deleted, cart is deleted)
- Client → Wishlists
- Product → ProductVariants
- Product → ProductImages
- Order → OrderItems

### NO CASCADE (Preserve Historical Data)
- Order → Client (orders remain even if client deleted)
- OrderItem → Product (order items keep product reference)
- Review → Client (reviews remain for moderation)
