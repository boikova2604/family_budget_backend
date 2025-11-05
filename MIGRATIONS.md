# Database Migrations Guide

This project uses Alembic for database migrations with automatic model detection.

## Quick Start

### Using Makefile (Recommended)

```bash
# Create a new migration (auto-generate from model changes)
make migrate-create

# Check current migration status
make migrate-current

# View migration history
make migrate-history

# Check if database is up to date
make migrate-check

# Apply migrations
make db-migrate

# Rollback one migration
make db-downgrade

# Reset database (downgrade all, then upgrade all)
make db-reset
```

### Using Docker Compose

```bash
# Create migration
docker compose -f docker/docker-compose.yml exec fastapi_app_uv python scripts/migrate.py create "Add new field"

# Apply migrations
docker compose -f docker/docker-compose.yml exec fastapi_app_uv alembic upgrade head

# Check status
docker compose -f docker/docker-compose.yml exec fastapi_app_uv alembic current
```

### Using Scripts Directly

```bash
# From project root
cd src/database
python scripts/migrate.py create "Add new field"
alembic upgrade head
```

## Migration Workflow

### 1. Making Model Changes

When you modify SQLAlchemy models:

1. **Edit your model files** in `src/routers/*/models.py`
2. **Create migration**: `make migrate-create`
3. **Review generated migration** in `src/database/alembic/versions/`
4. **Apply migration**: `make db-migrate`

### 2. Automatic Detection

The migration system automatically detects:
- New tables
- New columns
- Column type changes
- New indexes
- Foreign key constraints
- Enum changes

### 3. Manual Migrations

For complex changes, you can create empty migrations:

```bash
# Create empty migration
python scripts/migrate.py create-empty "Custom data migration"
```

Then edit the generated file in `src/database/alembic/versions/`.

## Configuration

### Environment Variables

- `POSTGRES_URL`: Database connection string (overrides alembic.ini)

### Model Registration

All models are automatically imported in `src/database/alembic/env.py`:
- `User` from `routers.auth.models`
- `Category` from `routers.category.models`  
- `Transaction` from `routers.transaction.models`

## Common Commands

### Check Migration Status
```bash
make migrate-current
# or
alembic current
```

### View Migration History
```bash
make migrate-history
# or
alembic history --verbose
```

### Apply All Pending Migrations
```bash
make db-migrate
# or
alembic upgrade head
```

### Rollback to Previous Migration
```bash
make db-downgrade
# or
alembic downgrade -1
```

### Rollback to Specific Migration
```bash
alembic downgrade <revision_id>
```

### Check for Issues
```bash
make migrate-check
# or
alembic check
```

## Troubleshooting

### Migration Conflicts

If you have migration conflicts:

1. **Check current state**: `make migrate-current`
2. **View history**: `make migrate-history`
3. **Resolve conflicts** by editing migration files
4. **Stamp database** if needed: `alembic stamp <revision>`

### Database Out of Sync

If your database is out of sync:

1. **Check status**: `make migrate-check`
2. **Reset if needed**: `make db-reset`
3. **Or manually fix**: `alembic stamp head`

### Model Import Issues

If models aren't detected:

1. **Check imports** in `src/database/alembic/env.py`
2. **Verify model files** are in correct locations
3. **Check Python path** in env.py

## Best Practices

1. **Always review** auto-generated migrations before applying
2. **Test migrations** on development database first
3. **Backup production** database before major migrations
4. **Use descriptive messages** for migrations
5. **Keep migrations small** and focused
6. **Never edit** applied migrations (create new ones instead)

## File Structure

```
src/database/
├── alembic.ini              # Alembic configuration
├── alembic/
│   ├── env.py               # Migration environment setup
│   ├── script.py.mako       # Migration template
│   └── versions/            # Migration files
│       ├── 607a92565c6d_initial_migration_with_user_model.py
│       └── 11a0c622999b_add_category_and_transaction_models.py
└── base.py                  # SQLAlchemy base class
```

## Advanced Usage

### Custom Migration Scripts

For complex data migrations, create custom scripts:

```python
# In migration file
def upgrade():
    # Custom logic here
    op.execute("UPDATE users SET status = 'active' WHERE status IS NULL")

def downgrade():
    # Rollback logic here
    op.execute("UPDATE users SET status = NULL WHERE status = 'active'")
```

### Multiple Database Support

To support multiple databases, modify `env.py` to handle different database URLs based on environment.

### Migration Dependencies

Use `depends_on` in migration files for complex dependency chains:

```python
depends_on = Union[str, Sequence[str], None] = ['other_migration_id']
```



