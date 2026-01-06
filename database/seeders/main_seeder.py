"""
Main seeder coordinator.
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import AsyncSessionLocal
from database.seeders.base import BaseSeeder
from database.seeders.project_seeder import ProjectSeeder
from database.seeders.user_seeder import UserSeeder
from database.seeders.user_to_project_seeder import UserToProjectSeeder
from database.seeders.user_group_seeder import UserGroupSeeder
from database.seeders.user_to_group_seeder import UserToGroupSeeder
from database.seeders.external_object_seeder import ExternalObjectSeeder
from database.seeders.permission_seeder import PermissionSeeder


async def run_seed(session: AsyncSession) -> None:
    """
    Run all seeders in correct order.

    Args:
        session: Database session
    """
    print("=" * 60)
    print("Starting database seeding...")
    print("=" * 60)

    # 1. Seed projects (without owners first)
    project_seeder = ProjectSeeder(session)
    projects = await project_seeder.seed()

    # 2. Seed users
    user_seeder = UserSeeder(session, projects)
    users = await user_seeder.seed()

    # 3. Update projects with owners (after users are created)
    from database.models import Project
    from sqlalchemy import select, update
    
    # Get zero users (potential owners)
    zero_users = [u for u in users if u.project_id is None]
    
    # Update first two projects with owners
    if zero_users and len(projects) >= 2:
        for i in range(min(2, len(zero_users))):
            stmt = update(Project).where(Project.ID == projects[i].ID).values(owner_id=zero_users[i].ID)
            await session.execute(stmt)
        
        await session.commit()
        # Refresh projects to get updated owner_id
        for project in projects[:2]:
            await session.refresh(project)

    # 3. Seed user to project relationships
    user_to_project_seeder = UserToProjectSeeder(session, users, projects)
    user_to_projects = await user_to_project_seeder.seed()

    # 4. Seed user groups
    user_group_seeder = UserGroupSeeder(session, projects)
    groups = await user_group_seeder.seed()

    # 5. Seed user to group relationships
    user_to_group_seeder = UserToGroupSeeder(session, users, groups)
    user_to_groups = await user_to_group_seeder.seed()

    # 6. Seed external objects
    external_object_seeder = ExternalObjectSeeder(session, projects)
    external_objects = await external_object_seeder.seed()

    # 7. Seed permissions
    permission_seeder = PermissionSeeder(session, groups, users, external_objects)
    permissions = await permission_seeder.seed()

    print("=" * 60)
    print("Database seeding completed successfully!")
    print("=" * 60)
    print(f"Summary:")
    print(f"  - Projects: {len(projects)}")
    print(f"  - Users: {len(users)}")
    print(f"  - User-Project relationships: {len(user_to_projects)}")
    print(f"  - User groups: {len(groups)}")
    print(f"  - User-Group relationships: {len(user_to_groups)}")
    print(f"  - External objects: {len(external_objects)}")
    print(f"  - Group permissions: {len(permissions['group_permissions'])}")
    print(f"  - User permissions: {len(permissions['user_permissions'])}")
    print("=" * 60)


async def main():
    """Main function to run seeder."""
    async with AsyncSessionLocal() as session:
        try:
            await run_seed(session)
        except Exception as e:
            await session.rollback()
            print(f"Error during seeding: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
