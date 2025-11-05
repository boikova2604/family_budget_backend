#!/usr/bin/env python3
"""
Script to apply database migrations to remote server.

This script applies all pending migrations to the remote database.
"""

import os
import sys
import subprocess
from pathlib import Path

# Add src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir.parent  # We're already in src/scripts, so parent is src/
sys.path.insert(0, str(src_dir))

from config import postgres_cfg


def apply_migrations():
    """Apply all pending migrations to the remote database."""
    print("🚀 Applying migrations to remote database...")
    
    # Set environment variable for database URL
    os.environ["POSTGRES_URL"] = postgres_cfg.url
    
    # Change to database directory
    database_dir = src_dir / "database"
    
    try:
        # Check current migration status
        print("📋 Checking current migration status...")
        result = subprocess.run(
            ["alembic", "current"],
            cwd=database_dir,
            capture_output=True,
            text=True
        )
        print(f"Current status: {result.stdout.strip()}")
        
        # Apply all migrations
        print("🔄 Applying migrations...")
        result = subprocess.run(
            ["alembic", "upgrade", "head"],
            cwd=database_dir,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Migrations applied successfully!")
            print(result.stdout)
        else:
            print("❌ Error applying migrations:")
            print(result.stderr)
            return False
            
        # Verify final status
        print("🔍 Verifying final status...")
        result = subprocess.run(
            ["alembic", "current"],
            cwd=database_dir,
            capture_output=True,
            text=True
        )
        print(f"Final status: {result.stdout.strip()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Main function."""
    print("🗄️  Database Migration Deployer")
    print("=" * 50)
    print(f"Database URL: {postgres_cfg.url}")
    print("=" * 50)
    
    if apply_migrations():
        print("\n🎉 All migrations applied successfully!")
        sys.exit(0)
    else:
        print("\n💥 Migration failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
