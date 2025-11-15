"""
Configuration management for NutriMCP.
Loads and validates environment variables.

Environment variables can be set in:
1. System environment variables (checked first)
2. .env file in project root (fallback)
"""
import os
from dotenv import load_dotenv

# Load from .env file if it exists (won't override existing system env vars)
load_dotenv(override=False)

# Supabase configuration
# These will use system env vars if available, otherwise fall back to .env
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Validate required environment variables
if not SUPABASE_URL:
    raise ValueError(
        "SUPABASE_URL environment variable is required.\n"
        "Set it as a system environment variable or add to .env file."
    )

if not SUPABASE_KEY:
    raise ValueError(
        "SUPABASE_KEY environment variable is required.\n"
        "Set it as a system environment variable or add to .env file."
    )

