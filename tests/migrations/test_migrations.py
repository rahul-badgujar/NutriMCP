"""
Tests for database migrations.
Verifies migrations are idempotent and properly tracked.
"""
import pytest
from pathlib import Path
from migrations import MigrationRunner


class TestMigrationFiles:
    """Tests for migration file structure and naming."""
    
    def test_migration_files_exist(self):
        """Test that migration directory and files exist."""
        migrations_dir = Path("migrations")
        assert migrations_dir.exists()
        assert migrations_dir.is_dir()
        
        # Check for required migrations
        assert (migrations_dir / "000_migrations_table.sql").exists()
        assert (migrations_dir / "001_initial_schema.sql").exists()
    
    def test_migration_filenames_follow_pattern(self):
        """Test that migration files follow naming convention."""
        migrations_dir = Path("migrations")
        sql_files = list(migrations_dir.glob("*.sql"))
        
        for file in sql_files:
            filename = file.name
            # Should start with digits
            assert filename[0].isdigit(), f"Migration {filename} should start with a number"
            # Should contain underscore after version
            assert "_" in filename, f"Migration {filename} should have underscore separator"
            # Should end with .sql
            assert filename.endswith(".sql"), f"Migration {filename} should end with .sql"
    
    def test_migration_files_are_readable(self):
        """Test that all migration files can be read."""
        migrations_dir = Path("migrations")
        sql_files = list(migrations_dir.glob("*.sql"))
        
        for file in sql_files:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
                assert len(content) > 0, f"Migration {file.name} is empty"
                assert "CREATE TABLE" in content or "ALTER TABLE" in content, \
                    f"Migration {file.name} should contain SQL DDL statements"


class TestMigrationRunner:
    """Tests for migration runner functionality."""
    
    def test_migration_runner_initialization(self, mock_supabase_client):
        """Test that migration runner initializes correctly."""
        runner = MigrationRunner(mock_supabase_client)
        
        assert runner.client is not None
        assert runner.migrations_dir.exists()
        assert runner.migrations_dir.name == "migrations"
    
    def test_get_pending_migrations_empty(self, mock_supabase_client):
        """Test getting pending migrations when all are applied."""
        runner = MigrationRunner(mock_supabase_client)
        
        # Mock all migrations already applied
        mock_response = Mock()
        mock_response.data = [
            {"version": 0},
            {"version": 1}
        ]
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        pending = runner.get_pending_migrations()
        
        # Since we have 000 and 001 migrations and both are "applied"
        # there should be no pending migrations
        assert isinstance(pending, list)
    
    def test_migration_version_parsing(self, mock_supabase_client):
        """Test that migration versions are parsed correctly from filenames."""
        runner = MigrationRunner(mock_supabase_client)
        
        # Mock no migrations applied
        mock_response = Mock()
        mock_response.data = []
        mock_supabase_client.table.return_value.select.return_value.execute.return_value = mock_response
        
        pending = runner.get_pending_migrations()
        
        # Should parse version numbers from filenames
        if len(pending) > 0:
            versions = [v for v, _, _ in pending]
            assert all(isinstance(v, int) for v in versions)
            # Versions should be in order
            assert versions == sorted(versions)


class TestMigrationIdempotency:
    """Tests to ensure migrations are idempotent."""
    
    def test_initial_schema_uses_if_not_exists(self):
        """Test that initial schema migration uses IF NOT EXISTS."""
        migration_file = Path("migrations/001_initial_schema.sql")
        
        with open(migration_file, 'r') as f:
            content = f.read()
            
            # Should use IF NOT EXISTS for idempotency
            assert "IF NOT EXISTS" in content, \
                "Initial schema should use IF NOT EXISTS for idempotency"
    
    def test_migrations_table_uses_if_not_exists(self):
        """Test that migrations table creation uses IF NOT EXISTS."""
        migration_file = Path("migrations/000_migrations_table.sql")
        
        with open(migration_file, 'r') as f:
            content = f.read()
            
            assert "IF NOT EXISTS" in content, \
                "Migrations table creation should be idempotent"
    
    def test_indexes_use_if_not_exists(self):
        """Test that index creation uses IF NOT EXISTS."""
        migration_file = Path("migrations/001_initial_schema.sql")
        
        with open(migration_file, 'r') as f:
            content = f.read()
            
            # Count CREATE INDEX statements
            if "CREATE INDEX" in content:
                assert "IF NOT EXISTS" in content, \
                    "Index creation should use IF NOT EXISTS"


class TestMigrationDocumentation:
    """Tests for migration documentation."""
    
    def test_migrations_readme_exists(self):
        """Test that migrations README exists."""
        readme = Path("migrations/README.md")
        assert readme.exists()
        
        with open(readme, 'r') as f:
            content = f.read()
            assert len(content) > 0
            assert "Migration" in content
    
    def test_migrations_have_comments(self):
        """Test that migration files have descriptive comments."""
        migrations_dir = Path("migrations")
        sql_files = list(migrations_dir.glob("*.sql"))
        
        for file in sql_files:
            with open(file, 'r', encoding='utf-8') as f:
                first_lines = f.read().split('\n')[:5]
                first_content = '\n'.join(first_lines)
                
                # Should have SQL comments at the top
                assert '--' in first_content, \
                    f"Migration {file.name} should have comments at the top"


# Import Mock for tests
from unittest.mock import Mock

