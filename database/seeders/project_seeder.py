"""
Seeder for projects.
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Project
from database.seeders.base import BaseSeeder


class ProjectSeeder(BaseSeeder):
    """Seeder for projects."""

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
        for data in projects_data:
            project = Project(**data)
            self.session.add(project)
            projects.append(project)

        await self.session.commit()
        for project in projects:
            await self.session.refresh(project)

        self.log(f"Created {len(projects)} projects")
        return projects
