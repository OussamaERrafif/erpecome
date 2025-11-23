# E-commerce FastAPI Backend - New Features Documentation

This document describes the new features added to the e-commerce FastAPI project.

## 📁 Static Files and Media Handling

### Directory Structure
```
backend/
├── static/
│   └── images/
│       └── products/       # Product images
└── media/
    └── uploads/            # User uploads
```

### Features
- **File Upload Utilities** (`utils/file_handler.py`)
  - Validates file types (jpg, jpeg, png, gif, webp)
  - Enforces maximum file size (5MB)
  - Generates unique filenames to prevent conflicts
  - Async file operations for better performance

### Usage Example
```python
from utils import save_product_image, get_file_url
from fastapi import UploadFile

# In your router
async def upload_product_image(file: UploadFile):
    filename = await save_product_image(file)
    url = get_file_url(filename, "product")
    return {"url": url}
```

### Accessing Files
- Product images: `http://localhost:8000/static/images/products/{filename}`
- Uploads: `http://localhost:8000/media/uploads/{filename}`

## 🔧 Middleware

### 1. Logging Middleware
Logs all incoming requests and outgoing responses with timing information.

**Features:**
- Request method, path, and client IP logging
- Response status code and processing time
- Adds `X-Process-Time` header to responses
- Structured logging with extra context

### 2. Error Handling Middleware
Catches unhandled exceptions and returns consistent error responses.

**Features:**
- Graceful error handling
- Prevents server crashes from unexpected errors
- Returns user-friendly error messages
- Detailed errors in debug mode

### 3. Rate Limiting Middleware
Prevents API abuse with configurable rate limits.

**Features:**
- Per-IP rate limiting
- Configurable requests per minute and per hour
- Rate limit headers in responses (`X-RateLimit-Limit`, `X-RateLimit-Remaining`)
- Exempts health check endpoints
- Returns HTTP 429 when limits exceeded

**Default Limits:**
- 60 requests per minute
- 1000 requests per hour

**Note:** Current implementation uses in-memory storage. For production with multiple workers, use Redis or similar.

## 🔌 Dependency Injection (`dependencies.py`)

Common dependency functions for use across routes.

### Available Dependencies

#### Database
```python
from dependencies import get_database

@router.get("/items")
def get_items(db: Session = Depends(get_database)):
    pass
```

#### Authentication (Placeholder)
```python
from dependencies import get_current_user, get_current_active_user, require_admin

@router.get("/protected")
def protected_route(user = Depends(get_current_user)):
    pass

@router.delete("/admin-only")
def admin_route(user = Depends(require_admin)):
    pass
```

#### Pagination
```python
from dependencies import get_pagination_params

@router.get("/items")
def list_items(pagination = Depends(get_pagination_params)):
    skip = pagination["skip"]
    limit = pagination["limit"]
    # Use skip and limit for pagination
```

#### Search and Filtering
```python
from dependencies import get_search_params

@router.get("/search")
def search_items(params = Depends(get_search_params)):
    query = params["q"]
    sort_by = params["sort_by"]
    order = params["order"]
```

## ⚠️ Exception Handlers

### Custom Exceptions (`exceptions.py`)
- `NotFoundException` - 404 errors
- `AlreadyExistsException` - 409 conflict errors
- `ValidationException` - 422 validation errors
- `UnauthorizedException` - 401 authentication errors
- `ForbiddenException` - 403 authorization errors
- `BadRequestException` - 400 bad request errors
- `DatabaseException` - 500 database errors
- `ServiceUnavailableException` - 503 service unavailable

### Usage Example
```python
from exceptions import NotFoundException, AlreadyExistsException

def get_product(product_id: int, db: Session):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise NotFoundException("Product", product_id)
    return product

def create_user(email: str, db: Session):
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise AlreadyExistsException("User", f"User with email '{email}' already exists")
    # Create user...
```

### Exception Handler Features (`exception_handlers.py`)
- Consistent error response format
- Automatic logging of errors
- Database integrity error handling
- Validation error formatting
- Debug mode for detailed errors

## 📝 Logging Configuration

### Features (`logging_config.py`)
- Colored console output for different log levels
- Rotating file handlers (prevents log files from growing too large)
- Separate error log file for ERROR and CRITICAL logs
- Structured logging with timestamps and context
- Daily log files with date-based naming

### Log Files Location
```
backend/logs/
├── app_20241114.log        # All logs
└── error_20241114.log      # Errors only
```

### Configuration
Set log level via environment variable:
```bash
export LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Usage in Code
```python
from logging_config import get_logger

logger = get_logger(__name__)

logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical issue")
```

## 🏥 Health Check Endpoints

### Available Endpoints

#### 1. `/api/v1/health` - Basic Health Check
Simple endpoint to verify service is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-11-14T10:30:00.000Z",
  "service": "E-commerce API"
}
```

#### 2. `/api/v1/status` - Detailed Status
Comprehensive status with database and system information.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-11-14T10:30:00.000Z",
  "service": "E-commerce API",
  "version": "1.0.0",
  "components": {
    "database": {
      "status": "healthy",
      "error": null
    },
    "api": {
      "status": "healthy"
    }
  },
  "system": {
    "python_version": "3.13.0",
    "platform": "Windows",
    "platform_release": "10"
  }
}
```

#### 3. `/api/v1/ping` - Quick Ping
Ultra-lightweight endpoint for quick availability checks.

**Response:**
```json
{
  "ping": "pong"
}
```

### Use Cases
- **Monitoring Tools:** Configure tools like Prometheus, Datadog to poll `/api/v1/health`
- **Load Balancers:** Use for health checks before routing traffic
- **CI/CD Pipelines:** Verify deployment success
- **Debugging:** Check `/api/v1/status` for detailed diagnostics

## 🚀 Installation and Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **The application will automatically create necessary directories:**
   - `static/images/products/`
   - `media/uploads/`
   - `logs/`

3. **Run the application:**
```bash
python app.py
```

Or with custom log level:
```bash
$env:LOG_LEVEL="DEBUG"; python app.py
```

## 📊 Middleware Execution Order

Middleware executes in reverse order of registration:

1. **ErrorHandlingMiddleware** (innermost) - Catches all errors
2. **LoggingMiddleware** - Logs requests/responses
3. **RateLimitMiddleware** - Rate limiting
4. **CORSMiddleware** (outermost) - CORS headers

## 🔒 Security Considerations

### Current Implementation
- Rate limiting is in-memory (single-process only)
- Authentication is a placeholder (needs real implementation)
- CORS allows all origins (should be restricted in production)

### Production Recommendations
1. Implement proper authentication (JWT, OAuth2)
2. Use Redis for distributed rate limiting
3. Configure CORS with specific allowed origins
4. Enable HTTPS only
5. Add request size limits
6. Implement API key authentication
7. Add security headers middleware
8. Use environment variables for secrets

## 📖 API Documentation

Access interactive API documentation:
- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:** http://localhost:8000/api/redoc

## 🧪 Testing Health Endpoints

```bash
# Basic health check
curl http://localhost:8000/api/v1/health

# Detailed status
curl http://localhost:8000/api/v1/status

# Quick ping
curl http://localhost:8000/api/v1/ping
```

## 📝 Next Steps

1. **Implement Authentication:**
   - Update `dependencies.py` with real JWT/OAuth2 logic
   - Add user session management
   - Implement token refresh

2. **Enhance File Upload:**
   - Add image resizing/optimization
   - Support multiple file uploads
   - Add virus scanning

3. **Improve Rate Limiting:**
   - Integrate Redis for distributed systems
   - Add endpoint-specific limits
   - Implement user-based limits

4. **Add More Monitoring:**
   - Integrate APM tools (New Relic, Datadog)
   - Add custom metrics
   - Implement distributed tracing
