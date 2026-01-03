"""
User permissions check service (async version with repositories).
"""
import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import PermissionsType
from repositories.user_to_project_repository import UserToProjectRepository
from repositories.external_objects_repository import ExternalObjectsRepository
from repositories.user_permissions_repository import UserPermissionsRepository
from repositories.user_group_repository import UserGroupRepository
from repositories.group_permissions_repository import GroupPermissionsRepository


async def check_user_permission(
    db: AsyncSession,
    user_id: uuid.UUID,
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    item_id: Optional[str],
    required_permission: PermissionsType
) -> bool:
    """
    Check if user has permission.

    Check logic:
    1. First check individual user permissions (user_permissions)
    2. If no individual permissions, check user group permissions (group_permissions)
    3. Permissions are evaluated by priority: READ < WRITE < DELETE < ADMIN

    Args:
        db: Async database session
        user_id: User ID
        project_id: Project ID
        entity_id: External object ID
        item_id: Item ID (optional)
        required_permission: Required permission

    Returns:
        True if permission exists, False otherwise
    """
    # Create repositories
    user_to_project_repo = UserToProjectRepository(db)
    external_objects_repo = ExternalObjectsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    user_group_repo = UserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    # Check user-project relationship
    user_to_project = await user_to_project_repo.get_by_user_and_project(user_id, project_id)
    if not user_to_project:
        return False

    # Check if external object exists in this project
    external_object = await external_objects_repo.get_by_project_and_id(project_id, entity_id)
    if not external_object:
        return False

    # Check individual user permissions
    user_permission = await user_permissions_repo.get_by_user_and_entity(
        user_id, entity_id, item_id
    )

    if user_permission:
        return _has_sufficient_permission(user_permission.permissions, required_permission)

    # Check permissions through user groups
    user_groups = await user_group_repo.get_user_groups(user_id, project_id)

    for group in user_groups:
        group_permission = await group_permissions_repo.get_by_group_and_entity(
            group.ID, entity_id, item_id
        )

        if group_permission:
            if _has_sufficient_permission(group_permission.permissions, required_permission):
                return True

    return False


def _has_sufficient_permission(
    user_permission: PermissionsType,
    required_permission: PermissionsType
) -> bool:
    """
    Check if user has sufficient permission for required permission.

    Permission hierarchy:
    - READ < WRITE < DELETE < ADMIN
    - ADMIN has all permissions
    - WRITE includes READ
    - DELETE includes READ and WRITE

    Args:
        user_permission: User permission
        required_permission: Required permission

    Returns:
        True if permission is sufficient
    """
    permission_hierarchy = {
        PermissionsType.READ: 1,
        PermissionsType.WRITE: 2,
        PermissionsType.DELETE: 3,
        PermissionsType.ADMIN: 4,
    }

    if user_permission == PermissionsType.ADMIN:
        return True

    if required_permission == PermissionsType.READ:
        return True  # All permissions include READ

    user_level = permission_hierarchy.get(user_permission, 0)
    required_level = permission_hierarchy.get(required_permission, 0)

    return user_level >= required_level
