"""
AuthentityCore Client - Python SDK for AuthentityCore integration.
"""
from sso_client.client import AuthentityCoreClient
from sso_client.exceptions import (
    AuthentityCoreException,
    AuthenticationError,
    NotFoundError,
    PermissionDenied,
    ValidationError,
    APIError
)

# Backward compatibility alias
SSOClient = AuthentityCoreClient
SSOException = AuthentityCoreException

__version__ = "1.0.0"

__all__ = [
    "AuthentityCoreClient",
    "SSOClient",  # Backward compatibility
    "AuthentityCoreException",
    "SSOException",  # Backward compatibility
    "AuthenticationError",
    "NotFoundError",
    "PermissionDenied",
    "ValidationError",
    "APIError",
]

