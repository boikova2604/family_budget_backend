"""Create budget schema and move tables

Revision ID: create_budget_schema
Revises: d3e0ea167771
Create Date: 2025-10-18 06:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'create_budget_schema'
down_revision: Union[str, Sequence[str], None] = 'd3e0ea167771'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create budget schema
    op.execute(sa.text("CREATE SCHEMA IF NOT EXISTS budget"))
    
    # Move enum type to budget schema if it exists in public
    op.execute(sa.text("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'categorytype' AND typnamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'public')) THEN
                ALTER TYPE categorytype SET SCHEMA budget;
            END IF;
        END $$;
    """))
    
    # Move users table to budget schema
    op.execute(sa.text("ALTER TABLE IF EXISTS public.users SET SCHEMA budget"))
    
    # Move categories table to budget schema
    op.execute(sa.text("ALTER TABLE IF EXISTS public.categories SET SCHEMA budget"))
    
    # Move transactions table to budget schema
    op.execute(sa.text("ALTER TABLE IF EXISTS public.transactions SET SCHEMA budget"))
    
    # Move alembic_version table to budget schema if it exists
    op.execute(sa.text("ALTER TABLE IF EXISTS public.alembic_version SET SCHEMA budget"))


def downgrade() -> None:
    """Downgrade schema."""
    # Move tables back to public schema
    op.execute(sa.text("ALTER TABLE IF EXISTS budget.transactions SET SCHEMA public"))
    op.execute(sa.text("ALTER TABLE IF EXISTS budget.categories SET SCHEMA public"))
    op.execute(sa.text("ALTER TABLE IF EXISTS budget.users SET SCHEMA public"))
    op.execute(sa.text("ALTER TABLE IF EXISTS budget.alembic_version SET SCHEMA public"))
    
    # Move enum back to public schema
    op.execute(sa.text("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'categorytype' AND typnamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'budget')) THEN
                ALTER TYPE budget.categorytype SET SCHEMA public;
            END IF;
        END $$;
    """))
    
    # Drop budget schema (only if empty)
    op.execute(sa.text("DROP SCHEMA IF EXISTS budget CASCADE"))

