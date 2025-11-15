# Database Migrations

This directory contains SQL migration files for the NutriMCP database schema.

## Migration Naming Convention

Migration files follow the pattern: `{version}_{description}.sql`

- **version**: 3-digit number (001, 002, etc.)
- **description**: Snake_case description of the migration

Example: `001_initial_schema.sql`

## How Migrations Work

1. On server startup, the migration runner checks for pending migrations
2. Migrations are applied in numerical order
3. Applied migrations are tracked in the `schema_migrations` table
4. Each migration runs exactly once

## Adding New Migrations

To add a new migration:

1. Create a new `.sql` file with the next version number
2. Write your schema changes using standard SQL
3. Use `IF NOT EXISTS` and `IF EXISTS` for idempotency when possible
4. Restart the server to apply the migration automatically

## Manual Application

If automatic migration fails (Supabase Python client limitations):

1. Go to your Supabase Dashboard → SQL Editor
2. Run the migration SQL files in order
3. Manually record the migration:
   ```sql
   INSERT INTO schema_migrations (version, name) 
   VALUES (1, 'initial_schema');
   ```

## Migration History

| Version | Name | Description |
|---------|------|-------------|
| 000 | migrations_table | Creates migration tracking table |
| 001 | initial_schema | Creates all Phase 1 tables and indexes |

## Best Practices

- **Never modify existing migrations** - Create new ones instead
- **Test migrations** on a development database first
- **Use transactions** for complex migrations
- **Add comments** explaining non-obvious changes
- **Keep migrations atomic** - one logical change per file
- **Use reversible operations** when possible

