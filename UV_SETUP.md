# Using UV with NutriMCP

This project uses [uv](https://github.com/astral-sh/uv) for fast Python package management.

## Why UV?

- ⚡ **10-100x faster** than pip
- 🔒 **Reliable** - Reproducible installs with lock file
- 🎯 **Simple** - One tool for environments and packages
- 🐍 **Python version management** - Built-in Python installation

## Quick Start with UV

### 1. Install UV

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Via pip (if you prefer):**
```bash
pip install uv
```

### 2. Setup Project

```bash
# Navigate to project
cd C:\Dev\Personal\NutriMCP

# Create virtual environment and install dependencies
uv sync

# This automatically:
# - Creates a .venv directory
# - Installs all dependencies from pyproject.toml
# - Creates uv.lock for reproducible installs
```

### 3. Activate Environment

**Windows:**
```powershell
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

Or use `uv run` to run commands without activating (recommended):

### 4. Start Server

**Option A: With uv run (recommended)**
```bash
uv run python mcp_server.py
```

**Option B: With activated environment**
```bash
.venv\Scripts\activate  # Windows
python mcp_server.py
```

## Common UV Commands

### Install Dependencies
```bash
# Install all dependencies
uv sync

# Install dev dependencies too
uv sync --all-extras

# Install specific extra
uv sync --extra dev
```

### Add New Dependency
```bash
# Add a runtime dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name

# Add with version constraint
uv add "package-name>=1.0.0"
```

### Remove Dependency
```bash
uv remove package-name
```

### Update Dependencies
```bash
# Update all dependencies
uv sync --upgrade

# Update specific package
uv sync --upgrade-package package-name
```

### Run Commands
```bash
# Run Python script
uv run python script.py

# Run pytest
uv run pytest

# Run with coverage
uv run pytest --cov

# Run MCP server
uv run python mcp_server.py
```

### Python Version Management
```bash
# Install specific Python version
uv python install 3.11

# Use specific Python version
uv python pin 3.11

# List available Python versions
uv python list
```

## Project Structure

```
NutriMCP/
├── pyproject.toml     # Project metadata and dependencies
├── uv.lock           # Lock file for reproducible installs
├── .venv/            # Virtual environment (created by uv)
├── requirements.txt  # Kept for backwards compatibility
└── ...
```

## Migration from pip/venv

If you were using pip and venv before:

```bash
# Old way
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# New way with uv
uv sync
uv run python mcp_server.py
```

## Environment Variables

UV works seamlessly with environment variables:

```bash
# Set env vars (Windows)
$env:SUPABASE_URL="your-url"
$env:SUPABASE_KEY="your-key"

# Run server with uv
uv run python mcp_server.py
```

## Testing with UV

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=. --cov-report=html

# Run specific test file
uv run pytest tests/unit/test_models.py

# Run with verbose output
uv run pytest -v
```

## Development Workflow

```bash
# 1. Clone project
git clone <repo>
cd NutriMCP

# 2. Setup with uv
uv sync --all-extras

# 3. Configure environment (if not using system vars)
# Create .env file with Supabase credentials

# 4. Run server
uv run python mcp_server.py

# 5. Run tests
uv run pytest

# 6. Add new dependency
uv add new-package

# 7. Update dependencies
uv sync --upgrade
```

## Benefits Over pip/venv

| Feature | pip + venv | uv |
|---------|-----------|-----|
| **Speed** | Slow | 10-100x faster |
| **Lock file** | Manual (pip freeze) | Automatic (uv.lock) |
| **Python management** | Manual install | Built-in |
| **Dependency resolution** | Basic | Advanced |
| **Reproducible builds** | Requires extra work | Built-in |
| **Cross-platform** | Platform-specific issues | Consistent everywhere |

## Troubleshooting

### UV command not found

**Solution:**
```bash
# Reinstall uv
pip install uv

# Or use the installer
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Permission errors on Windows

**Solution:**
Run PowerShell as Administrator or use:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Virtual environment not activating

**Solution:**
Use `uv run` instead of manually activating:
```bash
uv run python mcp_server.py
```

### Dependencies not installing

**Solution:**
```bash
# Remove lock file and retry
rm uv.lock
uv sync
```

### Python version mismatch

**Solution:**
```bash
# Install correct Python version
uv python install 3.11

# Pin the version
uv python pin 3.11

# Recreate environment
rm -rf .venv
uv sync
```

## Integration with MCP Clients

### Claude Desktop

Configure to use uv:

```json
{
  "mcpServers": {
    "nutrimcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "C:\\Dev\\Personal\\NutriMCP",
        "python",
        "mcp_server.py"
      ],
      "env": {
        "SUPABASE_URL": "your-url",
        "SUPABASE_KEY": "your-key"
      }
    }
  }
}
```

Or use the Python from uv's venv:

```json
{
  "mcpServers": {
    "nutrimcp": {
      "command": "C:\\Dev\\Personal\\NutriMCP\\.venv\\Scripts\\python.exe",
      "args": ["mcp_server.py"],
      "cwd": "C:\\Dev\\Personal\\NutriMCP",
      "env": {
        "SUPABASE_URL": "your-url",
        "SUPABASE_KEY": "your-key"
      }
    }
  }
}
```

## CI/CD with UV

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      
      - name: Install dependencies
        run: uv sync --all-extras
      
      - name: Run tests
        run: uv run pytest
```

## Additional Resources

- [UV Documentation](https://docs.astral.sh/uv/)
- [UV GitHub](https://github.com/astral-sh/uv)
- [pyproject.toml Reference](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## Quick Reference

```bash
# Installation
curl -LsSf https://astral.sh/uv/install.sh | sh  # Unix
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows

# Project setup
uv sync                    # Install dependencies
uv sync --all-extras      # Install with dev dependencies

# Running
uv run python script.py   # Run any Python script
uv run pytest            # Run tests

# Managing dependencies
uv add package           # Add dependency
uv remove package        # Remove dependency
uv sync --upgrade        # Update all dependencies

# Python versions
uv python install 3.11   # Install Python version
uv python list          # List installed versions
```

## Comparison to Other Tools

- **vs pip**: 10-100x faster, better dependency resolution
- **vs poetry**: Simpler, faster, no separate tool for virtual environments
- **vs pipenv**: Much faster, modern tooling
- **vs conda**: Lighter weight, Python-focused

UV is the modern choice for Python projects! 🚀

