"""
Script to create initial migration.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from alembic.config import Config
from alembic import command
from config import get_settings

def main():
    """Create initial migration."""
    import os
    
    # Change to database directory (alembic expects to be run from there)
    os.chdir(project_root / "database")
    
    # Get settings
    settings = get_settings()
    
    # Create Alembic config
    alembic_cfg = Config("alembic.ini")
    
    # Set database URL
    alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)
    
    # Create migration
    print("Creating initial migration...")
    command.revision(
        alembic_cfg,
        autogenerate=True,
        message="initial migration"
    )
    print("Migration created successfully!")

if __name__ == "__main__":
    main()

