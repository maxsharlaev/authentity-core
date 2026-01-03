"""
Internal API module.
"""
from api.internal.projects import router as projects_router
from api.internal.users import router as users_router
from api.internal.groups import router as groups_router
from api.internal.permissions import router as permissions_router
from api.internal.external_objects import router as external_objects_router

__all__ = [
    "projects_router",
    "users_router",
    "groups_router",
    "permissions_router",
    "external_objects_router",
]















