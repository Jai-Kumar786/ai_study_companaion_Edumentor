"""Core utilities and configurations"""

from .logging_config import setup_logging, get_logger, PerformanceLogger
from .error_handlers import (
    EdumentorException,
    DatabaseException,
    CacheException,
    ResourceNotFoundException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    AIModelException,
    register_exception_handlers
)

__all__ = [
    'setup_logging',
    'get_logger',
    'PerformanceLogger',
    'EdumentorException',
    'DatabaseException',
    'CacheException',
    'ResourceNotFoundException',
    'ValidationException',
    'AuthenticationException',
    'AuthorizationException',
    'AIModelException',
    'register_exception_handlers'
]
