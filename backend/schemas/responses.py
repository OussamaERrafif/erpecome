from datetime import datetime
from typing import Dict, List, Optional, Any, Generic, TypeVar
from uuid import UUID
from pydantic import BaseModel, Field

from .base import BaseModelWithUUID

# Generic type for paginated responses
T = TypeVar('T')

# 14. API Response Models

class APIResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Any] = None
    errors: Optional[List[str]] = None
    timestamp: datetime

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool

class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    errors: Optional[List[str]] = None
    timestamp: datetime
    request_id: Optional[str] = None

class ValidationErrorResponse(BaseModel):
    success: bool = False
    message: str = "Validation failed"
    errors: Dict[str, List[str]]
    timestamp: datetime

class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: datetime

# Specific response models for different entities

class UserResponse(BaseModel):
    id: UUID
    email: str
    first_name: str
    last_name: str
    is_active: bool
    is_verified: bool
    created_at: datetime

class ProductResponse(BaseModel):
    id: UUID
    name: str
    sku: str
    price: float
    status: str
    category_name: Optional[str] = None
    image_url: Optional[str] = None

class OrderResponse(BaseModel):
    id: UUID
    order_number: str
    status: str
    total_amount: float
    created_at: datetime
    customer_email: str

class CartResponse(BaseModel):
    id: UUID
    items_count: int
    total_amount: float
    items: List[Dict[str, Any]]

# Authentication responses

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None

class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

# File upload responses

class FileUploadResponse(BaseModel):
    filename: str
    url: str
    size: int
    content_type: str

# Search responses

class SearchResult(BaseModel):
    id: UUID
    type: str
    title: str
    description: Optional[str] = None
    url: str
    score: float

class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[SearchResult]
    facets: Optional[Dict[str, Any]] = None

# Analytics responses

class AnalyticsResponse(BaseModel):
    period: str
    metrics: Dict[str, Any]
    chart_data: Optional[List[Dict[str, Any]]] = None

# Health check response

class HealthCheckResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]