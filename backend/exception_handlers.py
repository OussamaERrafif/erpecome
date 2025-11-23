import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from exceptions import BaseAPIException


logger = logging.getLogger(__name__)


async def base_exception_handler(request: Request, exc: BaseAPIException):
    """Handler for custom API exceptions"""
    logger.warning(
        f"API Exception: {exc.detail}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "status_code": exc.status_code
        }
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handler for validation errors"""
    logger.warning(
        f"Validation error on {request.method} {request.url.path}",
        extra={"errors": exc.errors()}
    )
    
    # Format validation errors
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors
        }
    )


async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handler for database integrity errors"""
    logger.error(
        f"Database integrity error on {request.method} {request.url.path}",
        exc_info=True
    )
    
    # Extract meaningful message from integrity error
    error_msg = str(exc.orig) if hasattr(exc, 'orig') else str(exc)
    
    # Common integrity errors
    if "UNIQUE constraint failed" in error_msg or "duplicate key" in error_msg.lower():
        detail = "A record with this information already exists"
    elif "FOREIGN KEY constraint failed" in error_msg or "foreign key" in error_msg.lower():
        detail = "Referenced record does not exist"
    elif "NOT NULL constraint failed" in error_msg:
        detail = "Required field is missing"
    else:
        detail = "Database constraint violation"
    
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": detail, "error": error_msg if logger.level == logging.DEBUG else None}
    )


async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Handler for general SQLAlchemy errors"""
    logger.error(
        f"Database error on {request.method} {request.url.path}",
        exc_info=True
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Database error occurred",
            "error": str(exc) if logger.level == logging.DEBUG else None
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handler for unexpected exceptions"""
    logger.error(
        f"Unexpected error on {request.method} {request.url.path}",
        exc_info=True
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error": str(exc) if logger.level == logging.DEBUG else None
        }
    )


def register_exception_handlers(app):
    """Register all exception handlers with the FastAPI app"""
    from fastapi.exceptions import RequestValidationError
    
    app.add_exception_handler(BaseAPIException, base_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
