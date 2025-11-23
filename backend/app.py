import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import create_tables
from routers import (
    users, clients, roles, products, orders, health, cart, reviews, wishlists,
    addresses, payments, shipping, returns, inventory,
    audit, fulfillment_centers, marketing, shipments, auth
)
from middleware import LoggingMiddleware, ErrorHandlingMiddleware, RateLimitMiddleware
from exception_handlers import register_exception_handlers
from logging_config import setup_logging

# Setup logging
log_level = os.getenv("LOG_LEVEL", "INFO")
setup_logging(level=log_level)

# Create tables on startup
create_tables()

app = FastAPI(
    title="E-commerce API",
    description="A FastAPI-based e-commerce backend",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Register exception handlers
register_exception_handlers(app)

# Add middleware (order matters - they execute in reverse order)
# 1. CORS (outermost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Rate limiting
app.add_middleware(
    RateLimitMiddleware,
    requests_per_minute=60,
    requests_per_hour=1000
)

# 3. Logging
app.add_middleware(LoggingMiddleware)

# 4. Error handling (innermost)
app.add_middleware(ErrorHandlingMiddleware)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the E-commerce API",
        "version": "1.0.0",
        "docs": "/api/docs"
    }


# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(roles.router, prefix="/api/v1", tags=["roles"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])
app.include_router(clients.router, prefix="/api/v1", tags=["clients"])
app.include_router(products.router, prefix="/api/v1", tags=["products"])
app.include_router(orders.router, prefix="/api/v1", tags=["orders"])
app.include_router(cart.router, prefix="/api/v1", tags=["cart"])
app.include_router(reviews.router, prefix="/api/v1", tags=["reviews"])
app.include_router(wishlists.router, prefix="/api/v1", tags=["wishlists"])
app.include_router(addresses.router, prefix="/api/v1", tags=["addresses"])
app.include_router(payments.router, prefix="/api/v1", tags=["payments"])
app.include_router(shipping.router, prefix="/api/v1", tags=["shipping"])
app.include_router(returns.router, prefix="/api/v1", tags=["returns"])
app.include_router(inventory.router, prefix="/api/v1", tags=["inventory"])
app.include_router(audit.router, prefix="/api/v1", tags=["audit"])
app.include_router(fulfillment_centers.router, prefix="/api/v1", tags=["fulfillment-centers"])
app.include_router(marketing.router, prefix="/api/v1", tags=["marketing"])
app.include_router(shipments.router, prefix="/api/v1", tags=["shipments"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)