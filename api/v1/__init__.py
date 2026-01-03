"""
External API v1 module.
"""
from api.v1.auth import router as auth_router
from api.v1.permissions import router as permissions_router
from api.v1.info import router as info_router

__all__ = [
    "auth_router",
    "permissions_router",
    "info_router",
]















