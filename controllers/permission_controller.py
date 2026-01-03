"""
Controller for permission management.
"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import PermissionsType, UserPermissions, GroupPermissions
from repositories.user_permissions_repository import UserPermissionsRepository
from repositories.group_permissions_repository import GroupPermissionsRepository
from services.permission_service import check_user_permission
from controllers.base_controller import BaseController


class PermissionController(BaseController):
    """Controller for permission operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.user_permissions_repo = UserPermissionsRepository(session)
        self.group_permissions_repo = GroupPermissionsRepository(session)

    async def check_user_permission(
        self,
        user_id: UUID,
        project_id: UUID,
        entity_id: UUID,
        item_id: Optional[str],
        required_permission: PermissionsType
    ) -> bool:
        """
        Check if user has required permission.

        Args:
            user_id: User ID
            project_id: Project ID
            entity_id: External object ID
            item_id: Item ID (optional)
            required_permission: Required permission

        Returns:
            True if user has permission
        """
        return await check_user_permission(
            db=self.session,
            user_id=user_id,
            project_id=project_id,
            entity_id=entity_id,
            item_id=item_id,
            required_permission=required_permission
        )

    async def create_user_permission(
        self,
        user_id: UUID,
        entity_id: UUID,
        permissions: PermissionsType,
        item_id: Optional[str] = None
    ) -> UserPermissions:
        """
        Create user permission.

        Args:
            user_id: User ID
            entity_id: External object ID
            permissions: Permission type
            item_id: Item ID (optional)

        Returns:
            Created permission
        """
        perm = await self.user_permissions_repo.create(
            user_id=user_id,
            entity_id=entity_id,
            item_id=item_id,
            permissions=permissions
        )
        return perm

    async def create_group_permission(
        self,
        group_id: UUID,
        entity_id: UUID,
        permissions: PermissionsType,
        item_id: Optional[str] = None
    ) -> GroupPermissions:
        """
        Create group permission.

        Args:
            group_id: Group ID
            entity_id: External object ID
            permissions: Permission type
            item_id: Item ID (optional)

        Returns:
            Created permission
        """
        perm = await self.group_permissions_repo.create(
            group_id=group_id,
            entity_id=entity_id,
            item_id=item_id,
            permissions=permissions
        )
        return perm

    async def get_user_permissions(
        self,
        user_id: UUID,
        entity_id: Optional[UUID] = None
    ) -> List[UserPermissions]:
        """
        Get user permissions.

        Args:
            user_id: User ID
            entity_id: External object ID (optional, if None returns all permissions)

        Returns:
            List of permissions
        """
        if entity_id:
            perm = await self.user_permissions_repo.get_by_user_and_entity(user_id, entity_id, None)
            return [perm] if perm else []
        else:
            return await self.user_permissions_repo.get_by_user_id(user_id)

    async def get_group_permissions(
        self,
        group_id: UUID,
        entity_id: Optional[UUID] = None
    ) -> List[GroupPermissions]:
        """
        Get group permissions.

        Args:
            group_id: Group ID
            entity_id: External object ID (optional, if None returns all permissions)

        Returns:
            List of permissions
        """
        if entity_id:
            perm = await self.group_permissions_repo.get_by_group_and_entity(group_id, entity_id, None)
            return [perm] if perm else []
        else:
            return await self.group_permissions_repo.get_by_group_id(group_id)

    async def update_permission(
        self,
        perm_id: UUID,
        entity_id: Optional[UUID] = None,
        item_id: Optional[str] = None,
        permissions: Optional[PermissionsType] = None
    ) -> UserPermissions | GroupPermissions:
        """
        Update permission.

        Args:
            perm_id: Permission ID
            entity_id: New external object ID (optional)
            item_id: New item ID (optional)
            permissions: New permission type (optional)

        Returns:
            Updated permission

        Raises:
            HTTPException: If permission not found
        """
        update_data = {}
        if entity_id is not None:
            update_data["entity_id"] = entity_id
        if item_id is not None:
            update_data["item_id"] = item_id
        if permissions is not None:
            update_data["permissions"] = permissions

        # Try user permissions first
        user_perm = await self.user_permissions_repo.get_by_id(perm_id)
        if user_perm:
            if not update_data:
                return user_perm
            updated_perm = await self.user_permissions_repo.update(perm_id, **update_data)
            if updated_perm:
                return updated_perm

        # Try group permissions
        group_perm = await self.group_permissions_repo.get_by_id(perm_id)
        if group_perm:
            if not update_data:
                return group_perm
            updated_perm = await self.group_permissions_repo.update(perm_id, **update_data)
            if updated_perm:
                return updated_perm

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )

    async def delete_permission(self, perm_id: UUID) -> bool:
        """
        Delete permission.

        Args:
            perm_id: Permission ID

        Returns:
            True if deleted, False if not found
        """
        # Try user permissions first
        success = await self.user_permissions_repo.delete(perm_id)
        if success:
            return True

        # Try group permissions
        success = await self.group_permissions_repo.delete(perm_id)
        return success

    async def get_project_permissions(self, project_id: UUID) -> dict:
        """
        Get all permissions in project (user and group permissions).

        Args:
            project_id: Project ID

        Returns:
            Dictionary with user_permissions and group_permissions
        """
        from repositories.user_group_repository import UserGroupRepository
        from repositories.user_to_project_repository import UserToProjectRepository
        from database.models import UserToProject

        user_to_project_repo = UserToProjectRepository(self.session)
        group_repo = UserGroupRepository(self.session)

        # Get all users in project
        user_to_projects = await user_to_project_repo.filter(UserToProject.project_id == project_id)
        user_ids = [utp.user_id for utp in user_to_projects]

        # Get all groups in project
        groups = await group_repo.get_by_project_id(project_id)
        group_ids = [group.ID for group in groups]

        user_permissions = []
        for user_id in user_ids:
            perms = await self.user_permissions_repo.get_by_user_id(user_id)
            for perm in perms:
                user_permissions.append(perm)

        group_permissions = []
        for group_id in group_ids:
            perms = await self.group_permissions_repo.get_by_group_id(group_id)
            for perm in perms:
                group_permissions.append(perm)

        return {
            "user_permissions": user_permissions,
            "group_permissions": group_permissions
        }















