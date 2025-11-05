#!/usr/bin/env python3
"""
Database migration management script.

This script provides convenient commands for managing database migrations
using Alembic with automatic model detection.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Optional

# Add src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir.parent  # We're already in src/scripts, so parent is src/
sys.path.insert(0, str(src_dir))

from config import postgres_cfg


class MigrationManager:
    """Manages database migrations using Alembic."""
    
    def __init__(self):
        self.alembic_dir = src_dir / "database"
        self.alembic_ini = self.alembic_dir / "alembic.ini"
        
    def _run_command(self, command: list[str], cwd: Optional[Path] = None) -> int:
        """Run a command and return the exit code."""
        if cwd is None:
            cwd = self.alembic_dir
            
        print(f"Running: {' '.join(command)}")
        result = subprocess.run(command, cwd=cwd, capture_output=False)
        return result.returncode
    
    def create_migration(self, message: str, autogenerate: bool = True) -> int:
        """Create a new migration."""
        if autogenerate:
            command = ["alembic", "revision", "--autogenerate", "-m", message]
        else:
            command = ["alembic", "revision", "-m", message]
        
        return self._run_command(command)
    
    def upgrade(self, revision: str = "head") -> int:
        """Upgrade database to a specific revision."""
        command = ["alembic", "upgrade", revision]
        return self._run_command(command)
    
    def downgrade(self, revision: str) -> int:
        """Downgrade database to a specific revision."""
        command = ["alembic", "downgrade", revision]
        return self._run_command(command)
    
    def current(self) -> int:
        """Show current revision."""
        command = ["alembic", "current"]
        return self._run_command(command)
    
    def history(self) -> int:
        """Show migration history."""
        command = ["alembic", "history", "--verbose"]
        return self._run_command(command)
    
    def check(self) -> int:
        """Check if database is up to date."""
        command = ["alembic", "check"]
        return self._run_command(command)
    
    def stamp(self, revision: str) -> int:
        """Stamp database with a specific revision."""
        command = ["alembic", "stamp", revision]
        return self._run_command(command)
    
    def show(self, revision: str) -> int:
        """Show a specific revision."""
        command = ["alembic", "show", revision]
        return self._run_command(command)


def main():
    """Main CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python migrate.py <command> [args...]")
        print("\nCommands:")
        print("  create <message>     - Create new migration with autogenerate")
        print("  create-empty <message> - Create empty migration")
        print("  upgrade [revision]   - Upgrade to revision (default: head)")
        print("  downgrade <revision>  - Downgrade to revision")
        print("  current              - Show current revision")
        print("  history              - Show migration history")
        print("  check                - Check if database is up to date")
        print("  stamp <revision>     - Stamp database with revision")
        print("  show <revision>      - Show specific revision")
        sys.exit(1)
    
    manager = MigrationManager()
    command = sys.argv[1]
    
    # Set environment variable for database URL
    os.environ["POSTGRES_URL"] = postgres_cfg.url
    
    if command == "create":
        if len(sys.argv) < 3:
            print("Error: Migration message required")
            sys.exit(1)
        message = sys.argv[2]
        exit_code = manager.create_migration(message, autogenerate=True)
        
    elif command == "create-empty":
        if len(sys.argv) < 3:
            print("Error: Migration message required")
            sys.exit(1)
        message = sys.argv[2]
        exit_code = manager.create_migration(message, autogenerate=False)
        
    elif command == "upgrade":
        revision = sys.argv[2] if len(sys.argv) > 2 else "head"
        exit_code = manager.upgrade(revision)
        
    elif command == "downgrade":
        if len(sys.argv) < 3:
            print("Error: Revision required for downgrade")
            sys.exit(1)
        revision = sys.argv[2]
        exit_code = manager.downgrade(revision)
        
    elif command == "current":
        exit_code = manager.current()
        
    elif command == "history":
        exit_code = manager.history()
        
    elif command == "check":
        exit_code = manager.check()
        
    elif command == "stamp":
        if len(sys.argv) < 3:
            print("Error: Revision required for stamp")
            sys.exit(1)
        revision = sys.argv[2]
        exit_code = manager.stamp(revision)
        
    elif command == "show":
        if len(sys.argv) < 3:
            print("Error: Revision required for show")
            sys.exit(1)
        revision = sys.argv[2]
        exit_code = manager.show(revision)
        
    else:
        print(f"Error: Unknown command '{command}'")
        sys.exit(1)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
