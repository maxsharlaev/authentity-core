"""
Seeder for user to project relationships.
"""
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import UserToProject, User, Project
from database.seeders.base import BaseSeeder


class UserToProjectSeeder(BaseSeeder):
    """Seeder for user to project relationships."""

    def __init__(self, session: AsyncSession, users: List[User], projects: List[Project]):
        """
        Initialize user to project seeder.

        Args:
            session: Database session
            users: List of users
            projects: List of projects
        """
        super().__init__(session)
        self.users = users
        self.projects = projects

    async def seed(self) -> List[UserToProject]:
        """
        Seed user to project relationships.

        Returns:
            List of created user to project relationships
        """
        self.log("Starting user to project relationships seeding...")

        # Separate zero users and project users
        zero_users = [u for u in self.users if u.project_id is None]
        project_users = [u for u in self.users if u.project_id is not None]

        relationships = []

        # Zero users can be added to multiple projects
        # admin -> all projects
        # superuser -> first 2 projects
        for zero_user in zero_users:
            if zero_user.name == "admin":
                # Admin gets access to all projects
                for project in self.projects:
                    rel = UserToProject(user_id=zero_user.ID, project_id=project.ID)
                    self.session.add(rel)
                    relationships.append(rel)
            elif zero_user.name == "superuser":
                # Superuser gets access to first 2 projects
                for project in self.projects[:2]:
                    rel = UserToProject(user_id=zero_user.ID, project_id=project.ID)
                    self.session.add(rel)
                    relationships.append(rel)

        # Project users get access to their own project
        for user in project_users:
            rel = UserToProject(user_id=user.ID, project_id=user.project_id)
            self.session.add(rel)
            relationships.append(rel)

        await self.session.commit()
        for rel in relationships:
            await self.session.refresh(rel)

        self.log(f"Created {len(relationships)} user to project relationships")
        return relationships

