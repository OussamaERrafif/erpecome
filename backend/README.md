# E-commerce System - Modular Architecture

This project has been restructured into a comprehensive modular architecture suitable for FastAPI and SQLAlchemy, covering all aspects of an e-commerce platform.

## Directory Structure

```
backend/
├── schemas/           # Pydantic models for API requests/responses
│   ├── __init__.py
│   ├── enums.py       # All enumerations
│   ├── base.py        # Base models and mixins
│   ├── users.py       # User management and authentication
│   ├── addresses.py   # Address management
│   ├── products.py    # Product catalog and variants
│   ├── inventory.py   # Inventory management
│   ├── purchasing.py  # Suppliers and purchase orders
│   ├── cart.py        # Shopping cart
│   ├── orders.py      # Orders and fulfillment
│   ├── payments.py    # Payment processing
│   ├── returns.py     # Returns and refunds
│   ├── marketing.py   # Promotions and campaigns
│   ├── reviews.py     # Product reviews and ratings
│   ├── wishlists.py   # Wishlist functionality
│   ├── audit.py       # Audit logging
│   ├── responses.py   # API response models
│   ├── fulfillment_centers.py
│   ├── shipping.py    # Carriers, services, zones, rates
│   ├── shipments.py   # Shipments, tracking, delivery
│   ├── warehouse.py   # Locations and inventory
│   ├── operations.py  # Pick lists, packing
│   ├── analytics.py   # Metrics and exceptions
│   └── insurance.py   # Insurance and claims
├── models/            # SQLAlchemy database models
│   ├── __init__.py
│   ├── base.py        # Base class and mixins
│   ├── users.py       # User models
│   ├── addresses.py   # Address models
│   ├── products.py    # Product models
│   ├── inventory.py   # Inventory models
│   ├── purchasing.py  # Purchasing models
│   ├── cart.py        # Cart models
│   ├── orders.py      # Order models
│   ├── payments.py    # Payment models
│   ├── returns.py     # Return models
│   ├── marketing.py   # Marketing models
│   ├── reviews.py     # Review models
│   ├── wishlists.py   # Wishlist models
│   ├── audit.py       # Audit models
│   ├── fulfillment_centers.py
│   ├── shipping.py
│   ├── orders.py
│   └── shipments.py
├── db.sql            # Database schema
├── file.py           # Original comprehensive file
└── README.md         # This file
```

## Domain Modules

### 1. Users & Authentication (`users.py`)
- User management with profiles
- Email verification and sessions
- Authentication tokens

### 2. Addresses (`addresses.py`)
- Billing and shipping addresses
- Address validation and formatting

### 3. Products & Catalog (`products.py`)
- Product catalog with categories
- Product variants and attributes
- Product images and media

### 4. Inventory Management (`inventory.py`)
- Stock tracking and transactions
- Inventory locations and transfers
- Low stock alerts

### 5. Purchasing (`purchasing.py`)
- Supplier management
- Purchase orders and items
- Supplier communications

### 6. Shopping Cart (`cart.py`)
- Cart management for users and guests
- Cart items with product variants
- Cart expiration and cleanup

### 7. Orders & Fulfillment (`orders.py`)
- Order processing and management
- Order fulfillment routes
- Advanced fulfillment workflows

### 8. Payments (`payments.py`)
- Payment processing and gateways
- Refunds and payment methods
- Transaction logging

### 9. Returns & Refunds (`returns.py`)
- Return requests and processing
- Refund management
- Return authorization workflows

### 10. Marketing & Promotions (`marketing.py`)
- Promotions and discount codes
- Marketing campaigns
- Email campaign management

### 11. Reviews & Ratings (`reviews.py`)
- Product reviews and ratings
- Review moderation
- Rating summaries

### 12. Wishlists (`wishlists.py`)
- User wishlists
- Wishlist sharing
- Wishlist items management

### 13. Audit Logging (`audit.py`)
- Comprehensive audit trails
- Security event logging
- Compliance tracking

## Usage

### Importing Schemas
```python
# Import specific schemas
from schemas.users import UserCreate, UserUpdate
from schemas.products import ProductCreate, Product
from schemas.orders import OrderCreate, OrderFulfillmentRoute

# Or import from package
from schemas import User, Product, Order
```

### Importing Models
```python
# Import specific models
from models.users import User
from models.products import Product, Category
from models.orders import Order, OrderItem

# Or import from package
from models import User, Product, Order
```

### FastAPI Example
```python
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from schemas.users import UserCreate, User
from schemas.responses import SuccessResponse
from models import User as UserModel

app = FastAPI()

@app.post("/users/", response_model=User)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = UserModel(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

## Key Features

- **Modular Design**: Each domain area is separated into its own module
- **Pydantic Schemas**: For API validation and serialization
- **SQLAlchemy Models**: For database operations with proper relationships
- **Type Safety**: Full type hints throughout
- **UUID Primary Keys**: PostgreSQL-compatible UUIDs for all entities
- **Soft Deletes**: Optional soft delete functionality
- **Timestamps**: Automatic created_at/updated_at tracking
- **Enums**: Centralized enumerations for status types and constants
- **Relationships**: Proper foreign key relationships defined
- **Validation**: Comprehensive field validation with Pydantic

## Database Setup

The models are designed for PostgreSQL with UUID support. To use with other databases:

1. Adjust the imports in `models/base.py`
2. Change UUID fields to appropriate types for your database
3. Update any PostgreSQL-specific features

### Required Dependencies
```bash
pip install fastapi sqlalchemy psycopg2-binary pydantic uvicorn
```

### Database Connection
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://user:password@localhost/ecommerce"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

## Next Steps

1. **Set up FastAPI application**
2. **Configure database connection**
3. **Create routers for each domain**
4. **Implement CRUD operations**
5. **Add authentication and authorization**
6. **Set up Alembic for migrations**
7. **Configure CORS and middleware**
8. **Add input validation and error handling**
9. **Implement background tasks for email/order processing**
10. **Add comprehensive testing**

## API Structure Recommendations

```
api/v1/
├── auth/          # Authentication endpoints
├── users/         # User management
├── products/      # Product catalog
├── cart/          # Shopping cart
├── orders/        # Order management
├── payments/      # Payment processing
├── returns/       # Returns and refunds
├── reviews/       # Product reviews
├── wishlists/     # Wishlist management
└── admin/         # Administrative endpoints
```

## Development Guidelines

- Use the schema models for API input/output validation
- Use the SQLAlchemy models for database operations
- Follow RESTful API conventions
- Implement proper error handling and status codes
- Use dependency injection for database sessions
- Add comprehensive logging and monitoring
- Write unit and integration tests
- Use environment variables for configuration
- Implement rate limiting and security measures

## Contributing

When adding new features:
1. Create/update schemas in the appropriate domain file
2. Create/update SQLAlchemy models
3. Update the `__init__.py` files to export new classes
4. Update this README if adding new domains
5. Add proper validation and relationships
6. Test thoroughly before committing