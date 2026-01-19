"""
Script to reset database, run migrations and seed data.
"""
import asyncio
import sys
import subprocess
import argparse
import os
import io
import warnings
from pathlib import Path

# Suppress bcrypt version warning from passlib
# This is a known issue: passlib tries to read bcrypt.__about__.__version__
# which doesn't exist in newer bcrypt versions, but functionality works fine
warnings.filterwarnings("ignore", category=UserWarning, module="passlib")

# Suppress stderr output to catch passlib's bcrypt warning
# passlib prints "(trapped) error reading bcrypt version" directly to stderr
class FilteredStderr:
    def __init__(self, original):
        self.original = original
        self.buffer = []
    
    def write(self, text):
        # Filter out bcrypt version error messages
        if "(trapped) error reading bcrypt version" in text:
            return
        if "AttributeError: module 'bcrypt' has no attribute '__about__'" in text:
            return
        # Also filter traceback lines related to bcrypt
        if "File \"/usr/local/lib/python3.12/site-packages/passlib/handlers/bcrypt.py\"" in text:
            return
        if "version = _bcrypt.__about__.__version__" in text:
            return
        self.original.write(text)
    
    def flush(self):
        self.original.flush()
    
    def __getattr__(self, name):
        return getattr(self.original, name)

# Replace stderr before any imports
_original_stderr = sys.stderr
sys.stderr = FilteredStderr(_original_stderr)

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Now import modules - stderr is already filtered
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
        # Use direct SQL with CASCADE to handle circular dependencies
        from sqlalchemy import text
        
        # Drop all tables with CASCADE to handle foreign key constraints
        # Order matters: drop dependent tables first, then base tables
        tables_to_drop = [
            "user_to_project",
            "user_to_user_group",
            "token",
            "authorization_requests",
            "user_permissions",
            "group_permissions",
            "external_objects",
            "user_groups",
            "projects",
            "users"
        ]
        
        for table in tables_to_drop:
            try:
                await conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
                print(f"Dropped table: {table}")
            except Exception as e:
                print(f"Note: Could not drop table {table}: {e}")
        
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
        # Run alembic upgrade head with proper database URL
        import os
        from alembic.config import Config
        from alembic import command
        
        # Change to database directory (alembic expects to be run from there)
        original_cwd = os.getcwd()
        os.chdir(project_root / "database")
        
        try:
            alembic_cfg = Config("alembic.ini")
            settings = get_settings()
            alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)
            
            command.upgrade(alembic_cfg, "head")
            print("Migrations completed successfully")
        except Exception as e:
            print(f"Migration error: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
        finally:
            os.chdir(original_cwd)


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
