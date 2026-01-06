"""
Seeder for user groups.
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import UserGroup, Project
from database.seeders.base import BaseSeeder


class UserGroupSeeder(BaseSeeder):
    """Seeder for user groups."""

    def __init__(self, session: AsyncSession, projects: List[Project]):
        """
        Initialize user group seeder.

        Args:
            session: Database session
            projects: List of projects
        """
        super().__init__(session)
        self.projects = projects

    async def seed(self) -> List[UserGroup]:
        """
        Seed user groups (2-3 groups per project, total 6 groups).

        Returns:
            List of created user groups
        """
        self.log("Starting user groups seeding...")

        # Groups per project: 2 for first, 3 for second, 2 for third (total 7, but plan says 6, so let's do 2-2-2)
        groups_data = [
            # Project 1 (E-Commerce Platform)
            {"name": "Managers", "project_id": self.projects[0].ID},
            {"name": "Developers", "project_id": self.projects[0].ID},
            # Project 2 (Content Management System)
            {"name": "Editors", "project_id": self.projects[1].ID},
            {"name": "Authors", "project_id": self.projects[1].ID},
            # Project 3 (Analytics Dashboard)
            {"name": "Analysts", "project_id": self.projects[2].ID},
            {"name": "Viewers", "project_id": self.projects[2].ID},
        ]

        groups = []
        for data in groups_data:
            # Ensure active is set to True by default
            if "active" not in data:
                data["active"] = True
            group = UserGroup(**data)
            self.session.add(group)
            groups.append(group)

        await self.session.commit()
        for group in groups:
            await self.session.refresh(group)

        self.log(f"Created {len(groups)} user groups")
        return groups
