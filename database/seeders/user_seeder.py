"""
Seeder for users.
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User, Project
from database.seeders.base import BaseSeeder
from auth.password_service import get_password_hash


class UserSeeder(BaseSeeder):
    """Seeder for users."""

    def __init__(self, session: AsyncSession, projects: List[Project]):
        """
        Initialize user seeder.

        Args:
            session: Database session
            projects: List of projects
        """
        super().__init__(session)
        self.projects = projects

    async def seed(self) -> List[User]:
        """
        Seed users (2 zero users + 8 project users).

        Returns:
            List of created users
        """
        self.log("Starting users seeding...")

        # Zero users (project_id = None)
        zero_users_data = [
            {
                "name": "admin",
                "password": get_password_hash("admin123"),
                "data": {
                    "status": "active",
                    "tier": "premium",
                    "verification_status": "verified",
                    "flags": ["beta_tester", "system_admin"]
                }
            },
            {
                "name": "superuser",
                "password": get_password_hash("super123"),
                "data": {
                    "status": "active",
                    "tier": "premium",
                    "verification_status": "verified",
                    "flags": ["system_admin"]
                }
            },
        ]

        # Project users (8 users distributed across projects)
        project_users_data = [
            {
                "name": "alice",
                "password": get_password_hash("alice123"),
                "project_id": self.projects[0].ID,
                "data": {
                    "status": "active",
                    "tier": "standard",
                    "verification_status": "verified",
                    "last_login_ip": "192.168.1.10"
                }
            },
            {
                "name": "bob",
                "password": get_password_hash("bob123"),
                "project_id": self.projects[0].ID,
                "data": {
                    "status": "active",
                    "tier": "premium",
                    "verification_status": "pending",
                    "flags": ["beta_tester"]
                }
            },
            {
                "name": "charlie",
                "password": get_password_hash("charlie123"),
                "project_id": self.projects[0].ID,
                "data": {
                    "status": "suspended",
                    "tier": "standard",
                    "verification_status": "verified",
                    "temp_restrictions": {
                        "until": "2025-02-01T00:00:00",
                        "reason": "suspicious_activity"
                    }
                }
            },
            {
                "name": "diana",
                "password": get_password_hash("diana123"),
                "project_id": self.projects[1].ID,
                "data": {
                    "status": "active",
                    "tier": "standard",
                    "verification_status": "verified"
                }
            },
            {
                "name": "eve",
                "password": get_password_hash("eve123"),
                "project_id": self.projects[1].ID,
                "data": {
                    "status": "active",
                    "tier": "premium",
                    "verification_status": "verified",
                    "permission_context": {
                        "feature_flags": ["advanced_analytics", "api_access"]
                    }
                }
            },
            {
                "name": "frank",
                "password": get_password_hash("frank123"),
                "project_id": self.projects[1].ID,
                "data": {
                    "status": "active",
                    "tier": "standard",
                    "verification_status": "pending"
                }
            },
            {
                "name": "grace",
                "password": get_password_hash("grace123"),
                "project_id": self.projects[2].ID,
                "data": {
                    "status": "active",
                    "tier": "standard",
                    "verification_status": "verified",
                    "login_count": 42
                }
            },
            {
                "name": "henry",
                "password": get_password_hash("henry123"),
                "project_id": self.projects[2].ID,
                "data": {
                    "status": "active",
                    "tier": "premium",
                    "verification_status": "verified",
                    "flags": ["beta_tester"],
                    "permission_context": {
                        "custom_settings": {"theme": "dark", "notifications": True}
                    }
                }
            },
        ]

        users = []

        # Create zero users
        for data in zero_users_data:
            user = User(**data)
            self.session.add(user)
            users.append(user)

        # Create project users
        for data in project_users_data:
            user = User(**data)
            self.session.add(user)
            users.append(user)

        await self.session.commit()
        for user in users:
            await self.session.refresh(user)

        self.log(f"Created {len(users)} users ({len(zero_users_data)} zero users, {len(project_users_data)} project users)")
        return users
