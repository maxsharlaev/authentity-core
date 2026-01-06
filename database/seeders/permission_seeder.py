"""
Seeder for permissions (group and user permissions).
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import (
    GroupPermissions,
    UserPermissions,
    UserGroup,
    User,
    ExternalObjects,
    PermissionsType,
)
from database.seeders.base import BaseSeeder


class PermissionSeeder(BaseSeeder):
    """Seeder for permissions."""

    def __init__(
        self,
        session: AsyncSession,
        groups: List[UserGroup],
        users: List[User],
        external_objects: List[ExternalObjects],
    ):
        """
        Initialize permission seeder.

        Args:
            session: Database session
            groups: List of user groups
            users: List of users
            external_objects: List of external objects
        """
        super().__init__(session)
        self.groups = groups
        self.users = users
        self.external_objects = external_objects

    async def seed(self) -> dict:
        """
        Seed permissions (group and user permissions).

        Returns:
            Dict with 'group_permissions' and 'user_permissions' lists
        """
        self.log("Starting permissions seeding...")

        # Group permissions by project
        groups_by_project = {}
        for group in self.groups:
            if group.project_id not in groups_by_project:
                groups_by_project[group.project_id] = []
            groups_by_project[group.project_id].append(group)

        objects_by_project = {}
        for obj in self.external_objects:
            if obj.project_id not in objects_by_project:
                objects_by_project[obj.project_id] = []
            objects_by_project[obj.project_id].append(obj)

        group_permissions = []
        user_permissions = []

        # Create group permissions
        for project_id, groups in groups_by_project.items():
            project_objects = objects_by_project.get(project_id, [])
            for group in groups:
                for obj in project_objects[:3]:  # Each group gets permissions for first 3 objects
                    # Managers/Editors/Analysts get ADMIN, others get WRITE
                    perm_type = PermissionsType.ADMIN if "Manager" in group.name or "Editor" in group.name or "Analyst" in group.name else PermissionsType.WRITE
                    perm = GroupPermissions(
                        group_id=group.ID,
                        entity_id=obj.ID,
                        permissions=perm_type,
                    )
                    self.session.add(perm)
                    group_permissions.append(perm)

        # Create user permissions (some users get individual permissions)
        project_users = [u for u in self.users if u.project_id is not None]
        for user in project_users[:4]:  # First 4 project users get individual permissions
            user_project_objects = objects_by_project.get(user.project_id, [])
            if user_project_objects:
                # User gets READ permission on first object
                obj = user_project_objects[0]
                perm = UserPermissions(
                    user_id=user.ID,
                    project_id=obj.project_id,  # Set project_id from external_object
                    entity_id=obj.ID,
                    permissions=PermissionsType.READ,
                )
                self.session.add(perm)
                user_permissions.append(perm)

        await self.session.commit()
        for perm in group_permissions + user_permissions:
            await self.session.refresh(perm)

        self.log(f"Created {len(group_permissions)} group permissions and {len(user_permissions)} user permissions")

        return {
            "group_permissions": group_permissions,
            "user_permissions": user_permissions,
        }
