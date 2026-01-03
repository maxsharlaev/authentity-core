"""
Script to reset database, run migrations and seed data.
"""
import asyncio
import sys
import subprocess
import argparse
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from database.models import Base
from database.session import engine
from database.seeders.main_seeder import run_seed
from database.session import AsyncSessionLocal
from config import get_settings


async def drop_all_tables():
    """Drop all database tables."""
    print("=" * 60)
    print("Dropping all database tables...")
    print("=" * 60)

    async with engine.begin() as conn:
        # Drop all tables
        await conn.run_sync(Base.metadata.drop_all)
        print("All tables dropped successfully")


async def run_migrations():
    """Run Alembic migrations or create tables if no migrations exist."""
    print("=" * 60)
    print("Running database migrations...")
    print("=" * 60)

    # Check if migrations directory has any migration files
    migrations_dir = project_root / "database" / "alembic" / "versions"
    migration_files = list(migrations_dir.glob("*.py")) if migrations_dir.exists() else []
    
    # Filter out __init__.py if exists
    migration_files = [f for f in migration_files if f.name != "__init__.py"]

    if not migration_files:
        print("No migration files found. Creating tables directly...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("Tables created successfully")
    else:
        # Run alembic upgrade head
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "alembic",
                "upgrade",
                "head",
            ],
            cwd=project_root / "database",
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            print(f"Migration error: {result.stderr}")
            sys.exit(1)

        print(result.stdout)
        print("Migrations completed successfully")


async def seed_database():
    """Seed database with test data."""
    async with AsyncSessionLocal() as session:
        try:
            await run_seed(session)
        except Exception as e:
            await session.rollback()
            print(f"Seeding error: {e}")
            raise


async def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Reset database, run migrations and seed data")
    parser.add_argument(
        "--skip-seed",
        action="store_true",
        help="Skip seeding database",
    )
    parser.add_argument(
        "--only-seed",
        action="store_true",
        help="Only run seeder without reset and migrations",
    )

    args = parser.parse_args()

    try:
        if not args.only_seed:
            await drop_all_tables()
            await run_migrations()

        if not args.skip_seed:
            await seed_database()
        else:
            print("Skipping database seeding")

        print("\n" + "=" * 60)
        print("Database reset completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
