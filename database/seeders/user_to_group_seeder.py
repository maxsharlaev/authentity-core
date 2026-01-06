"""
Seeder for user to user group relationships.
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import UserToUserGroup, User, UserGroup
from database.seeders.base import BaseSeeder


class UserToGroupSeeder(BaseSeeder):
    """Seeder for user to user group relationships."""

    def __init__(self, session: AsyncSession, users: List[User], groups: List[UserGroup]):
        """
        Initialize user to group seeder.

        Args:
            session: Database session
            users: List of users
            groups: List of user groups
        """
        super().__init__(session)
        self.users = users
        self.groups = groups

    async def seed(self) -> List[UserToUserGroup]:
        """
        Seed user to group relationships.

        Returns:
            List of created user to group relationships
        """
        self.log("Starting user to group relationships seeding...")

        # Group users by project
        project_groups = {}
        for group in self.groups:
            if group.project_id not in project_groups:
                project_groups[group.project_id] = []
            project_groups[group.project_id].append(group)

        relationships = []

        # Project users get assigned to groups in their project
        # alice -> Managers (project 1)
        # bob -> Developers (project 1)
        # charlie -> Managers (project 1)
        # diana -> Editors (project 2)
        # eve -> Authors (project 2)
        # frank -> Editors (project 2)
        # grace -> Analysts (project 3)
        # henry -> Viewers (project 3)

        user_group_mapping = {
            "alice": "Managers",
            "bob": "Developers",
            "charlie": "Managers",
            "diana": "Editors",
            "eve": "Authors",
            "frank": "Editors",
            "grace": "Analysts",
            "henry": "Viewers",
        }

        for user in self.users:
            if user.name in user_group_mapping:
                group_name = user_group_mapping[user.name]
                # Find group by name in user's project
                user_project_groups = project_groups.get(user.project_id, [])
                for group in user_project_groups:
                    if group.name == group_name:
                        rel = UserToUserGroup(user_id=user.ID, group_id=group.ID)
                        self.session.add(rel)
                        relationships.append(rel)
                        break

        await self.session.commit()
        for rel in relationships:
            await self.session.refresh(rel)

        self.log(f"Created {len(relationships)} user to group relationships")
        return relationships

