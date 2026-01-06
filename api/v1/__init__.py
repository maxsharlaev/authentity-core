"""
External API v1 module.
"""
from api.v1.auth import router as auth_router
from api.v1.permissions import router as permissions_router
from api.v1.info import router as info_router
from api.v1.users import router as users_router
from api.v1.groups import router as groups_router
from api.v1.external_objects import router as external_objects_router

__all__ = [
    "auth_router",
    "permissions_router",
    "info_router",
    "users_router",
    "groups_router",
    "external_objects_router",
]















