"""
Global error handlers and custom exceptions
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from typing import Union
import logging
import traceback
from datetime import datetime

logger = logging.getLogger(__name__)


# Custom Exceptions
class EdumentorException(Exception):
    """Base exception for Edumentor application"""
    def __init__(self, message: str, status_code: int = 500, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class DatabaseException(EdumentorException):
    """Database operation failed"""
    def __init__(self, message: str = "Database operation failed", details: dict = None):
        super().__init__(message, status_code=500, details=details)


class CacheException(EdumentorException):
    """Cache operation failed"""
    def __init__(self, message: str = "Cache operation failed", details: dict = None):
        super().__init__(message, status_code=500, details=details)


class ResourceNotFoundException(EdumentorException):
    """Resource not found"""
    def __init__(self, resource: str, resource_id: Union[int, str]):
        message = f"{resource} with ID {resource_id} not found"
        super().__init__(message, status_code=404, details={"resource": resource, "id": resource_id})


class ValidationException(EdumentorException):
    """Validation failed"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=400, details=details)


class AuthenticationException(EdumentorException):
    """Authentication failed"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class AuthorizationException(EdumentorException):
    """Authorization failed"""
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, status_code=403)


class AIModelException(EdumentorException):
    """AI model operation failed"""
    def __init__(self, message: str = "AI model operation failed", details: dict = None):
        super().__init__(message, status_code=500, details=details)


# Error Response Builder
def build_error_response(
    status_code: int,
    message: str,
    details: dict = None,
    request_id: str = None
) -> dict:
    """Build standardized error response"""
    error_response = {
        "error": {
            "status_code": status_code,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        }
    }
    
    if details:
        error_response["error"]["details"] = details
    
    if request_id:
        error_response["error"]["request_id"] = request_id
    
    return error_response


# Global Exception Handlers
async def edumentor_exception_handler(request: Request, exc: EdumentorException):
    """Handle custom Edumentor exceptions"""
    request_id = request.state.request_id if hasattr(request.state, 'request_id') else None
    
    logger.error(
        f"EdumentorException: {exc.message}",
        extra={
            "status_code": exc.status_code,
            "details": exc.details,
            "request_id": request_id,
            "path": request.url.path
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=build_error_response(
            status_code=exc.status_code,
            message=exc.message,
            details=exc.details,
            request_id=request_id
        )
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors"""
    request_id = request.state.request_id if hasattr(request.state, 'request_id') else None
    
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(
        f"Validation error on {request.url.path}",
        extra={
            "errors": errors,
            "request_id": request_id
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=build_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation error",
            details={"validation_errors": errors},
            request_id=request_id
        )
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """Handle SQLAlchemy database errors"""
    request_id = request.state.request_id if hasattr(request.state, 'request_id') else None
    
    # Log full traceback for debugging
    logger.error(
        f"Database error: {str(exc)}",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "traceback": traceback.format_exc()
        }
    )
    
    # Check for specific error types
    if isinstance(exc, IntegrityError):
        message = "Database integrity constraint violated"
        status_code = status.HTTP_409_CONFLICT
    else:
        message = "Database operation failed"
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    
    return JSONResponse(
        status_code=status_code,
        content=build_error_response(
            status_code=status_code,
            message=message,
            details={"error_type": exc.__class__.__name__},
            request_id=request_id
        )
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """Handle all other unhandled exceptions"""
    request_id = request.state.request_id if hasattr(request.state, 'request_id') else None
    
    # Log full traceback for debugging
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "exception_type": exc.__class__.__name__,
            "traceback": traceback.format_exc()
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=build_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="An unexpected error occurred",
            details={"error_type": exc.__class__.__name__},
            request_id=request_id
        )
    )


# Helper function to register all handlers
def register_exception_handlers(app):
    """Register all exception handlers with FastAPI app"""
    from fastapi.exceptions import RequestValidationError
    from sqlalchemy.exc import SQLAlchemyError
    
    app.add_exception_handler(EdumentorException, edumentor_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
    
    logger.info("Exception handlers registered successfully")
