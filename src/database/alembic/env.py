from logging.config import fileConfig
import os
import sys
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool
import sqlalchemy as sa

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Add the src directory to Python path for imports
current_dir = Path(__file__).parent
src_dir = current_dir.parent.parent
sys.path.insert(0, str(src_dir))

# Import base and all models for autogenerate support
from database.base import Base

# Import all models to register them with Base.metadata
# This ensures Alembic can detect all model changes
def import_all_models():
    """Import all model modules to register them with SQLAlchemy metadata."""
    try:
        # Import all model modules
        from routers.auth.models import User
        from routers.category.models import Category  
        from routers.transaction.models import Transaction
        
        # Import enums to ensure they're registered
        from routers.category.enums import CategoryType
        
        print(f"Successfully imported models: User, Category, Transaction")
        return True
    except ImportError as e:
        print(f"Warning: Could not import some models: {e}")
        return False

# Import all models (only when running in Alembic context)
if hasattr(context, 'config'):
    import_all_models()
else:
    # Always import models for autogenerate
    import_all_models()

# Set target metadata for Alembic
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def get_database_url() -> str:
    """Get database URL from environment or config."""
    # Try environment variable first
    url = os.getenv("POSTGRES_URL")
    if url:
        # Convert asyncpg URL to psycopg2 URL for Alembic
        if "+asyncpg" in url:
            url = url.replace("+asyncpg", "")
        return url
    
    # Fall back to config file
    url = config.get_main_option("sqlalchemy.url")
    if url:
        return url
    
    # Default fallback
    return "postgresql://postgres:postgres@localhost:5432/postgres"


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = get_database_url()
    
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,  # Compare column types
        compare_server_default=True,  # Compare server defaults
        version_table_schema="budget",  # Alembic version table in budget schema
        include_schemas=True,  # Include schema in comparisons
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    url = get_database_url()
    
    # Create engine with the URL
    connectable = engine_from_config(
        {"sqlalchemy.url": url},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        # Create budget schema if it doesn't exist
        connection.execute(sa.text("CREATE SCHEMA IF NOT EXISTS budget"))
        connection.commit()
        
        # Set search path to budget schema
        connection.execute(sa.text("SET search_path TO budget, public"))
        connection.commit()
        
        context.configure(
            connection=connection, 
            target_metadata=target_metadata,
            compare_type=True,  # Compare column types
            compare_server_default=True,  # Compare server defaults
            version_table_schema="budget",  # Alembic version table in budget schema
            include_schemas=True,  # Include schema in comparisons
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
