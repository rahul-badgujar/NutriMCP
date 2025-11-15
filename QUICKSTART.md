# NutriMCP Quick Start Guide

Get NutriMCP up and running in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- Git (if cloning from repository)
- Supabase account (free tier works great)

## Step 1: Project Setup

### Install UV (Fast Package Manager)

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Navigate to Project
```bash
cd C:\Dev\Personal\NutriMCP
```

### Install Dependencies with UV
```bash
# Creates virtual environment and installs all dependencies
uv sync

# Or install with dev dependencies (for testing)
uv sync --all-extras
```

This automatically:
- Creates `.venv` directory
- Installs FastMCP, Supabase, Pydantic, pytest
- Creates `uv.lock` for reproducible installs
- ⚡ 10-100x faster than pip!

### Alternative: Traditional pip/venv
If you prefer not to use uv:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

📚 **See [UV_SETUP.md](UV_SETUP.md) for complete uv documentation**

## Step 2: Supabase Setup

### 2.1 Create Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Click **"New Project"**
4. Fill in:
   - **Name**: NutriMCP (or any name)
   - **Database Password**: Choose a strong password
   - **Region**: Select closest to you
5. Click **"Create new project"** (takes ~2 minutes)

### 2.2 Get Your Credentials

Once project is created:

1. Go to **Project Settings** (gear icon in left sidebar)
2. Click **API** section
3. Copy these values:
   - **Project URL** (looks like: `https://xxxxx.supabase.co`)
   - **anon public key** (long string starting with `eyJ...`)

### 2.3 Configure Environment Variables

You have two options:

#### Option A: System Environment Variables (Recommended)

If you've already set system environment variables:

**Windows:**
```powershell
# Check they're set
echo $env:SUPABASE_URL
echo $env:SUPABASE_KEY
```

**macOS/Linux:**
```bash
# Check they're set
echo $SUPABASE_URL
echo $SUPABASE_KEY
```

✅ **If set, skip to Step 3!** The server will use your system variables automatically.

#### Option B: .env File (Alternative)

If you prefer using a `.env` file:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-public-key-here
```

⚠️ **Note**: System environment variables take precedence over `.env` file.

📚 **Detailed setup guide**: See [ENV_SETUP.md](ENV_SETUP.md) for complete instructions.

## Step 3: Database Schema Setup

### Option A: Automatic (Recommended)

The server will try to apply migrations automatically on first start.

**Just skip to Step 4** and the migrations will run when you start the server!

### Option B: Manual (If automatic fails)

If you prefer manual setup or automatic migration fails:

1. Go to your Supabase Dashboard
2. Click **SQL Editor** (in left sidebar)
3. Click **"New Query"**
4. Copy and paste the contents of `migrations/000_migrations_table.sql`
5. Click **"Run"**
6. Repeat for `migrations/001_initial_schema.sql`

You can verify by going to **Table Editor** - you should see these tables:
- `schema_migrations`
- `users`
- `foods`
- `meals`
- `meal_foods`
- `meal_templates`
- `meal_template_foods`

## Step 4: Start the Server

### Run the MCP Server

**Standard Mode (STDIO - for MCP clients):**
```bash
uv run python mcp_server.py
```

**HTTP Mode (for testing/development):**
```bash
# Start HTTP server on port 8000 (default)
uv run python mcp_server.py --http

# Or specify custom port
uv run python mcp_server.py --http 3000
```

**With activated environment:**
```bash
# Activate first
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Run in STDIO mode
python mcp_server.py

# Or HTTP mode
python mcp_server.py --http 8000
```

You should see:

```
============================================================
NutriMCP Server Starting...
============================================================
Checking for pending migrations...
✓ Database schema is up to date

[Server output continues...]
```

If migrations are pending, they'll run automatically and you'll see:
```
Applying migration 001: initial_schema...
✓ Migration 001 applied successfully
```

🎉 **Your server is now running!**

## Step 5: Connect via LLM Client

### For Claude Desktop (Example)

1. Open Claude Desktop settings
2. Add MCP server configuration:

```json
{
  "mcpServers": {
    "nutrimcp": {
      "command": "python",
      "args": ["C:\\Dev\\Personal\\NutriMCP\\mcp_server.py"],
      "env": {
        "SUPABASE_URL": "your-url-here",
        "SUPABASE_KEY": "your-key-here"
      }
    }
  }
}
```

3. Restart Claude Desktop
4. You should see NutriMCP tools available!

### For Other MCP Clients

Refer to your MCP client's documentation for server configuration.

## Step 6: Test Your Setup

### Quick Test via MCP Client

Try these commands through your LLM:

1. **Set up your profile:**
   ```
   "Set my daily nutrition goals to 2000 calories, 150g protein, 200g carbs, and 65g fat"
   ```

2. **Add a food:**
   ```
   "Add a food: Grilled Chicken Breast, 100g serving, 165 calories, 31g protein, 0g carbs, 3.6g fat"
   ```

3. **Log a meal:**
   ```
   "Log breakfast with 2 servings of the chicken I just added"
   ```

4. **Check your progress:**
   ```
   "Show me today's nutrition summary"
   ```

### Run Automated Tests (Optional)

**With UV:**
```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=. --cov-report=html

# Open coverage report
start htmlcov/index.html  # Windows
open htmlcov/index.html   # macOS
```

**With activated environment:**
```bash
pytest
pytest --cov=. --cov-report=html
```

## Troubleshooting

### Issue: "Module not found" errors

**Solution with UV:**
```bash
# Reinstall dependencies
uv sync

# Or try with clean install
rm -rf .venv uv.lock
uv sync
```

**Solution with pip/venv:**
```bash
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Issue: "Connection refused" or Supabase errors

**Solution:**
1. Check `.env` file exists and has correct values
2. Verify Supabase project is active (check dashboard)
3. Test credentials:
   ```bash
   python -c "from config import SUPABASE_URL, SUPABASE_KEY; print('URL:', SUPABASE_URL); print('Key:', SUPABASE_KEY[:20] + '...')"
   ```

### Issue: Migration fails

**Solution:**
1. Go to Supabase SQL Editor
2. Manually run migration files from `migrations/` directory
3. Record applied migrations:
   ```sql
   INSERT INTO schema_migrations (version, name) 
   VALUES (0, 'migrations_table'), (1, 'initial_schema');
   ```

### Issue: Server won't start

**Solution:**
1. Check Python version: `python --version` (need 3.8+)
2. Check for port conflicts
3. Look at error message for specific issues
4. Check logs for details

### Issue: "No such table" errors

**Solution:**
The database schema wasn't created. Follow **Option B** in Step 3 to manually create tables.

## Next Steps

Now that your server is running:

1. 📚 **Read the docs:**
   - [README.md](README.md) - Project overview
   - [DEVELOPMENT.md](DEVELOPMENT.md) - Development guide
   - [tests/README.md](tests/README.md) - Testing guide

2. 🧪 **Try the features:**
   - Create custom foods
   - Log meals
   - Create meal templates
   - Track daily progress

3. 🛠️ **Start developing:**
   - Follow TDD workflow
   - Add new features
   - Contribute improvements

## Common Commands

### With UV (Recommended)
```bash
# Start server
uv run python mcp_server.py

# Run tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=. --cov-report=html

# Add new dependency
uv add package-name

# Update dependencies
uv sync --upgrade

# Install everything
uv sync --all-extras
```

### Traditional (pip/venv)
```bash
# Start server (after activating venv)
python mcp_server.py

# Run tests
pytest

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Update dependencies
pip install -r requirements.txt
```

📚 **Full UV guide**: See [UV_SETUP.md](UV_SETUP.md)

## Environment Variables Reference

Required in `.env`:

| Variable | Description | Example |
|----------|-------------|---------|
| `SUPABASE_URL` | Your Supabase project URL | `https://xxxxx.supabase.co` |
| `SUPABASE_KEY` | Your Supabase anon public key | `eyJhbGc...` |

## Project Structure Quick Reference

```
NutriMCP/
├── mcp_server.py      # ← Start here - Main server
├── database.py        # Database operations
├── models.py          # Data models
├── config.py          # Configuration
├── migrations/        # Database migrations
├── tests/             # Test suite
├── .env              # ← Your credentials (create this)
└── requirements.txt   # Dependencies
```

## Support

- Check [README.md](README.md) for detailed documentation
- See [DEVELOPMENT.md](DEVELOPMENT.md) for development guide
- Review [tests/README.md](tests/README.md) for testing
- Check `.cursor/rules/` for coding standards

## Success! ✅

You should now have:
- ✅ Virtual environment set up
- ✅ Dependencies installed
- ✅ Supabase project configured
- ✅ Database schema created
- ✅ Server running
- ✅ Ready to track nutrition!

Happy tracking! 🥗💪

