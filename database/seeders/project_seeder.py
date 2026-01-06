"""
Seeder for projects.
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Project
from database.seeders.base import BaseSeeder


class ProjectSeeder(BaseSeeder):
    """Seeder for projects."""

    def __init__(self, session: AsyncSession, users: Optional[List] = None):
        """
        Initialize project seeder.

        Args:
            session: Database session
            users: List of users (optional, for setting owners)
        """
        super().__init__(session)
        self.users = users or []

    async def seed(self) -> List[Project]:
        """
        Seed projects.

        Returns:
            List of created projects
        """
        self.log("Starting projects seeding...")

        projects_data = [
            {"title": "E-Commerce Platform"},
            {"title": "Content Management System"},
            {"title": "Analytics Dashboard"},
        ]

        projects = []
        for i, data in enumerate(projects_data):
            project = Project(**data)
            project.active = True  # All projects are active by default
            # Set owner_id for first two projects if users are available
            # Use zero users (admin, superuser) as owners
            if i < 2 and self.users:
                # Find zero users (users without project_id)
                zero_users = [u for u in self.users if u.project_id is None]
                if zero_users and i < len(zero_users):
                    project.owner_id = zero_users[i].ID
            
            self.session.add(project)
            projects.append(project)

        await self.session.commit()
        for project in projects:
            await self.session.refresh(project)

        self.log(f"Created {len(projects)} projects")
        return projects
