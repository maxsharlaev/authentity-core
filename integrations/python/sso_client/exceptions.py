"""
AuthentityCore Client exceptions.
"""


class AuthentityCoreException(Exception):
    """Base exception for AuthentityCore client errors."""


# Backward compatibility alias
SSOException = AuthentityCoreException


class AuthenticationError(AuthentityCoreException):
    """Authentication failed."""
    pass


class NotFoundError(AuthentityCoreException):
    """Resource not found."""
    pass


class PermissionDenied(AuthentityCoreException):
    """Permission denied."""
    pass


class ValidationError(AuthentityCoreException):
    """Validation error."""
    pass


class APIError(AuthentityCoreException):
    """API error."""
    
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response

