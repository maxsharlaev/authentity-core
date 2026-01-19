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
            {
                "title": "E-Commerce Platform",
                "data": {
                    "oauth": {
                        "google": {
                            "client_id": "example-google-client-id.apps.googleusercontent.com",
                            "client_secret": "example-google-client-secret",
                            "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
                            "token_url": "https://oauth2.googleapis.com/token",
                            "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
                            "redirect_uri": "http://localhost:8000/api/v1/auth/oauth/google/callback",
                            "scope": "openid email profile"
                        }
                    }
                }
            },
            {
                "title": "Content Management System",
                "data": {
                    "oauth": {
                        "github": {
                            "client_id": "example-github-client-id",
                            "client_secret": "example-github-client-secret",
                            "auth_url": "https://github.com/login/oauth/authorize",
                            "token_url": "https://github.com/login/oauth/access_token",
                            "userinfo_url": "https://api.github.com/user",
                            "redirect_uri": "http://localhost:8000/api/v1/auth/oauth/github/callback",
                            "scope": "user:email"
                        }
                    }
                }
            },
            {"title": "Analytics Dashboard"},
        ]

        projects = []
        for i, data in enumerate(projects_data):
            # Extract data field if present
            project_data = data.pop("data", None)
            project = Project(**data)
            project.active = True  # All projects are active by default
            if project_data:
                project.data = project_data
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
