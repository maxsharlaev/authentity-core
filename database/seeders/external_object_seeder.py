"""
Seeder for external objects.
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import ExternalObjects, Project
from database.seeders.base import BaseSeeder


class ExternalObjectSeeder(BaseSeeder):
    """Seeder for external objects."""

    def __init__(self, session: AsyncSession, projects: List[Project]):
        """
        Initialize external object seeder.

        Args:
            session: Database session
            projects: List of projects
        """
        super().__init__(session)
        self.projects = projects

    async def seed(self) -> List[ExternalObjects]:
        """
        Seed external objects (3-5 objects per project, total 15 objects).

        Returns:
            List of created external objects
        """
        self.log("Starting external objects seeding...")

        objects_data = [
            # Project 1 (E-Commerce Platform) - 5 objects
            {"title": "Product Catalog", "project_id": self.projects[0].ID, "data": {"type": "catalog"}},
            {"title": "Order Management", "project_id": self.projects[0].ID, "data": {"type": "order"}},
            {"title": "Customer Database", "project_id": self.projects[0].ID, "data": {"type": "customer"}},
            {"title": "Payment Gateway", "project_id": self.projects[0].ID, "data": {"type": "payment"}},
            {"title": "Inventory System", "project_id": self.projects[0].ID, "data": {"type": "inventory"}},
            # Project 2 (Content Management System) - 5 objects
            {"title": "Article Repository", "project_id": self.projects[1].ID, "data": {"type": "article"}},
            {"title": "Media Library", "project_id": self.projects[1].ID, "data": {"type": "media"}},
            {"title": "User Comments", "project_id": self.projects[1].ID, "data": {"type": "comment"}},
            {"title": "Tag System", "project_id": self.projects[1].ID, "data": {"type": "tag"}},
            {"title": "Publication Queue", "project_id": self.projects[1].ID, "data": {"type": "queue"}},
            # Project 3 (Analytics Dashboard) - 5 objects
            {"title": "Report Generator", "project_id": self.projects[2].ID, "data": {"type": "report"}},
            {"title": "Data Visualization", "project_id": self.projects[2].ID, "data": {"type": "visualization"}},
            {"title": "Export Service", "project_id": self.projects[2].ID, "data": {"type": "export"}},
            {"title": "Alert System", "project_id": self.projects[2].ID, "data": {"type": "alert"}},
            {"title": "Dashboard Configuration", "project_id": self.projects[2].ID, "data": {"type": "config"}},
        ]

        objects = []
        for data in objects_data:
            obj = ExternalObjects(**data)
            self.session.add(obj)
            objects.append(obj)

        await self.session.commit()
        for obj in objects:
            await self.session.refresh(obj)

        self.log(f"Created {len(objects)} external objects")
        return objects

