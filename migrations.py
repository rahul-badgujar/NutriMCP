"""
Database migration system for NutriMCP.
Automatically applies SQL migrations on startup.
"""
import os
from pathlib import Path
from typing import List, Tuple
from supabase import Client
import config


class MigrationRunner:
    """Manages database schema migrations."""
    
    def __init__(self, client: Client):
        self.client = client
        self.migrations_dir = Path(__file__).parent / "migrations"
        
    def ensure_migrations_table(self):
        """Create the migrations tracking table if it doesn't exist."""
        sql = """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            id SERIAL PRIMARY KEY,
            version INTEGER UNIQUE NOT NULL,
            name TEXT NOT NULL,
            applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        """
        
        try:
            # Supabase doesn't expose raw SQL execution through the Python client easily
            # We need to use the REST API's RPC feature
            # First, let's create the table using a different approach
            self.client.postgrest.session.post(
                f"{config.SUPABASE_URL}/rest/v1/rpc/exec_sql",
                json={"query": sql},
                headers={
                    "apikey": config.SUPABASE_KEY,
                    "Authorization": f"Bearer {config.SUPABASE_KEY}",
                    "Content-Type": "application/json"
                }
            )
        except Exception:
            # If the RPC method doesn't exist, we'll try to check if table exists
            # by attempting to query it
            try:
                self.client.table("schema_migrations").select("version").limit(1).execute()
            except Exception:
                print("Warning: Could not create migrations table. Please create it manually:")
                print(sql)
    
    def get_applied_migrations(self) -> List[int]:
        """Get list of already applied migration versions."""
        try:
            result = self.client.table("schema_migrations").select("version").execute()
            return [row["version"] for row in result.data]
        except Exception:
            # Table might not exist yet
            return []
    
    def get_pending_migrations(self) -> List[Tuple[int, str, str]]:
        """
        Get list of pending migrations.
        Returns list of (version, name, sql_content) tuples.
        """
        if not self.migrations_dir.exists():
            return []
        
        applied = set(self.get_applied_migrations())
        pending = []
        
        # Get all .sql files in migrations directory
        migration_files = sorted(self.migrations_dir.glob("*.sql"))
        
        for file_path in migration_files:
            # Parse version from filename (e.g., "001_initial_schema.sql")
            filename = file_path.name
            try:
                version_str = filename.split("_")[0]
                version = int(version_str)
                name = filename[len(version_str)+1:-4]  # Remove version and .sql
                
                if version not in applied:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        sql_content = f.read()
                    pending.append((version, name, sql_content))
            except (ValueError, IndexError):
                print(f"Warning: Skipping invalid migration filename: {filename}")
                continue
        
        return sorted(pending, key=lambda x: x[0])
    
    def apply_migration(self, version: int, name: str, sql_content: str) -> bool:
        """
        Apply a single migration.
        Returns True if successful, False otherwise.
        """
        try:
            print(f"Applying migration {version:03d}: {name}...")
            
            # Execute the migration SQL
            # Note: Supabase Python client doesn't directly support raw SQL execution
            # We need to execute it through the PostgREST API
            response = self.client.postgrest.session.post(
                f"{config.SUPABASE_URL}/rest/v1/rpc/exec_sql",
                json={"query": sql_content},
                headers={
                    "apikey": config.SUPABASE_KEY,
                    "Authorization": f"Bearer {config.SUPABASE_KEY}",
                    "Content-Type": "application/json"
                }
            )
            
            if response.status_code not in (200, 201, 204):
                print(f"Warning: Migration execution returned status {response.status_code}")
                print("Note: Supabase may not support raw SQL execution through the Python client.")
                print("Please apply migrations manually through the Supabase SQL Editor.")
                return False
            
            # Record the migration as applied
            self.client.table("schema_migrations").insert({
                "version": version,
                "name": name
            }).execute()
            
            print(f"✓ Migration {version:03d} applied successfully")
            return True
            
        except Exception as e:
            print(f"✗ Error applying migration {version:03d}: {e}")
            print("Please apply this migration manually through the Supabase SQL Editor.")
            return False
    
    def run_migrations(self) -> Tuple[int, int]:
        """
        Run all pending migrations.
        Returns tuple of (applied_count, failed_count).
        """
        print("Checking for pending migrations...")
        
        # Ensure migrations table exists
        self.ensure_migrations_table()
        
        pending = self.get_pending_migrations()
        
        if not pending:
            print("✓ Database schema is up to date")
            return (0, 0)
        
        print(f"Found {len(pending)} pending migration(s)")
        
        applied_count = 0
        failed_count = 0
        
        for version, name, sql_content in pending:
            success = self.apply_migration(version, name, sql_content)
            if success:
                applied_count += 1
            else:
                failed_count += 1
                # Stop on first failure to maintain order
                break
        
        if failed_count > 0:
            print(f"\n⚠ Migration failed. Please apply remaining migrations manually.")
            print(f"See files in the 'migrations/' directory.")
        elif applied_count > 0:
            print(f"\n✓ Successfully applied {applied_count} migration(s)")
        
        return (applied_count, failed_count)


def run_migrations_on_startup(client: Client):
    """
    Convenience function to run migrations on server startup.
    """
    runner = MigrationRunner(client)
    applied, failed = runner.run_migrations()
    
    if failed > 0:
        print("\n" + "="*60)
        print("IMPORTANT: Some migrations could not be applied automatically.")
        print("Supabase's Python client has limited SQL execution support.")
        print("Please run the migration files manually:")
        print(f"  1. Go to your Supabase SQL Editor")
        print(f"  2. Run the SQL files in migrations/ directory in order")
        print("="*60 + "\n")
    
    return applied, failed

