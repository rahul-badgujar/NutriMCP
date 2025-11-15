# NutriMCP - Personal Nutrition Tracking System

A headless personal nutrition tracking system where LLM chat acts as the UI, communicating through an MCP server connected to a Supabase database.

## Overview

**Architecture:** LLM ↔ FastMCP Server ↔ Supabase (PostgreSQL)

- **No frontend, no UI** - All interactions happen conversationally through any MCP-compatible LLM
- **All logic in MCP tools** - Business logic lives in the MCP server
- **All data in Supabase** - PostgreSQL database for reliable persistence
- **Single user system** - Simplified for personal use

## Features (Phase 1)

✅ **Meal Logging** - Log meals with multiple foods and serving quantities  
✅ **Food Management** - Create custom foods with flexible nutritional data  
✅ **Daily Summaries** - View nutrition totals and goal progress  
✅ **Meal Editing** - Update or delete logged meals  
✅ **Meal Templates** - Save and reuse common meal configurations  
✅ **User Profile** - Set and track daily nutrition goals

## Tech Stack

- **FastMCP** - Python MCP server framework
- **Supabase** - PostgreSQL database with REST API
- **Pydantic** - Data validation and serialization

## Quick Start

🚀 **New to NutriMCP?** Follow the [QUICKSTART.md](QUICKSTART.md) guide for step-by-step setup instructions!

**TL;DR:**
```bash
# 1. Install UV (fast package manager)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows

# 2. Install dependencies
uv sync

# 3. Configure Supabase (use system env vars or .env file)
# Set SUPABASE_URL and SUPABASE_KEY

# 4. Start server (migrations run automatically)
uv run python mcp_server.py
```

**Alternative with pip/venv:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python mcp_server.py
```

## Installation

### 1. Clone and Install Dependencies

```bash
git clone <your-repo>
cd NutriMCP
pip install -r requirements.txt
```

### 2. Set Up Supabase

1. Create a new project at [supabase.com](https://supabase.com)
2. Copy your project URL and anon key
3. Create a `.env` file:

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Database Schema & Migrations

The database schema is managed through **automatic migrations**. When you start the server for the first time, it will attempt to apply all pending migrations automatically.

**Option A: Automatic (Recommended for local/testing)**

Just start the server (step 4 below) - migrations will run automatically!

**Option B: Manual (Required for Supabase hosted)**

Due to Supabase Python client limitations, you may need to run migrations manually:

1. Go to your Supabase Dashboard → SQL Editor
2. Run each migration file from the `migrations/` directory in order:
   - `migrations/000_migrations_table.sql`
   - `migrations/001_initial_schema.sql`

Alternatively, use the combined schema file:
```bash
# Copy the content of schema.sql and paste it into Supabase SQL Editor
```

See `migrations/README.md` for more details on how migrations work.

### 4. Run the MCP Server

```bash
python mcp_server.py
```

The server will start and be available for MCP connections.

## Nutritional Units

All nutritional data is stored in **standard international units**:

- **Calories**: kcal (kilocalories)
- **Protein**: grams (g)
- **Carbohydrates**: grams (g)
- **Fat**: grams (g)
- **Fiber**: grams (g)
- **Sugar**: grams (g)
- **Saturated Fat**: grams (g)

### Unit Conversion Support

The `create_food` tool accepts various input units and automatically converts them:

**Weight units:**
- g, gram, grams (base unit)
- kg, kilogram, kilograms
- mg, milligram, milligrams
- oz, ounce, ounces
- lb, pound, pounds

**Calorie units:**
- kcal, cal, calorie, calories

Example:
```json
{
  "name": "Protein Powder",
  "serving_size": "1 scoop (30g)",
  "protein": 25.0,
  "macro_unit": "g"
}
```

## MCP Tools Reference

### Food Management

#### `create_food`
Create a custom food with nutritional information.

**Parameters:**
- `name` (str) - Food name
- `serving_size` (str) - Serving description (e.g., "100g", "1 cup")
- `calories` (float, optional) - Calories per serving
- `protein` (float, optional) - Protein per serving
- `carbs` (float, optional) - Carbs per serving
- `fat` (float, optional) - Fat per serving
- `fiber` (float, optional) - Fiber per serving
- `sugar` (float, optional) - Sugar per serving
- `saturated_fat` (float, optional) - Saturated fat per serving
- `calories_unit` (str, default "kcal") - Unit for calories
- `macro_unit` (str, default "g") - Unit for all macros

**Example:**
```json
{
  "name": "Grilled Chicken Breast",
  "serving_size": "100g",
  "calories": 165,
  "protein": 31,
  "carbs": 0,
  "fat": 3.6,
  "macro_unit": "g"
}
```

#### `list_foods`
List all custom foods with optional search.

**Parameters:**
- `search` (str, optional) - Filter by food name

#### `delete_food`
Delete a custom food.

**Parameters:**
- `food_id` (str) - UUID of the food

### Meal Management

#### `log_meal`
Log a new meal with foods and quantities.

**Parameters:**
- `meal_name` (str) - Name of the meal (e.g., "Breakfast")
- `foods` (list) - List of `{food_id, quantity}` objects
- `meal_time` (str, optional) - ISO timestamp (defaults to now)
- `notes` (str, optional) - Meal notes

**Example:**
```json
{
  "meal_name": "Breakfast",
  "foods": [
    {"food_id": "uuid-1", "quantity": 2},
    {"food_id": "uuid-2", "quantity": 1.5}
  ],
  "notes": "Post-workout meal"
}
```

#### `get_meals`
Fetch logged meals with optional filtering.

**Parameters:**
- `start_date` (str, optional) - ISO date/datetime
- `end_date` (str, optional) - ISO date/datetime
- `limit` (int, optional) - Max number of results

#### `edit_meal`
Update an existing meal.

**Parameters:**
- `meal_id` (str) - UUID of the meal
- `meal_name` (str, optional) - New meal name
- `meal_time` (str, optional) - New timestamp
- `foods` (list, optional) - New foods list (replaces all)
- `notes` (str, optional) - New notes

#### `delete_meal`
Delete a logged meal.

**Parameters:**
- `meal_id` (str) - UUID of the meal

#### `get_daily_summary`
Get nutrition summary for a specific day.

**Parameters:**
- `target_date` (str, optional) - Date in YYYY-MM-DD format (defaults to today)

**Returns:**
- Total nutrition for the day
- Meal count
- Goal progress percentages

### Template Management

#### `create_meal_template`
Save a meal configuration as a reusable template.

**Parameters:**
- `template_name` (str) - Template name
- `foods` (list) - List of `{food_id, quantity}` objects

#### `list_meal_templates`
List all saved templates.

#### `use_meal_template`
Log a meal from a template.

**Parameters:**
- `template_id` (str) - UUID of the template
- `meal_name` (str) - Name for the logged meal
- `meal_time` (str, optional) - ISO timestamp
- `notes` (str, optional) - Meal notes

#### `delete_meal_template`
Delete a template.

**Parameters:**
- `template_id` (str) - UUID of the template

### User Profile

#### `get_user_profile`
Get user profile and nutrition goals.

#### `update_user_profile`
Update user profile and goals.

**Parameters:**
- `name` (str, optional) - User's name
- `daily_calorie_goal` (int, optional) - Daily calorie target (kcal)
- `daily_protein_goal` (int, optional) - Daily protein target (g)
- `daily_carbs_goal` (int, optional) - Daily carbs target (g)
- `daily_fat_goal` (int, optional) - Daily fat target (g)

## Usage Example

Here's a typical workflow through conversational interaction:

1. **Set up profile:**
   ```
   "Set my daily goals to 2000 calories, 150g protein, 200g carbs, and 65g fat"
   ```

2. **Add custom foods:**
   ```
   "Add a food: Grilled Chicken Breast, 100g serving, 165 calories, 31g protein, 0g carbs, 3.6g fat"
   ```

3. **Log a meal:**
   ```
   "Log breakfast: 2 servings of oatmeal and 1 banana"
   ```

4. **Check progress:**
   ```
   "Show me today's nutrition summary"
   ```

5. **Create a template:**
   ```
   "Save my current breakfast as a template called 'Standard Breakfast'"
   ```

6. **Use template later:**
   ```
   "Log tomorrow's breakfast using my Standard Breakfast template"
   ```

## Data Model

### Relationships

```
users (1)
foods (many) ──┐
               ├── meal_foods ── meals (many)
               └── meal_template_foods ── meal_templates (many)
```

### Key Design Decisions

1. **Flexible Nutrition Data** - All nutritional fields are optional except calories
2. **Quantity-Based System** - Foods are defined per serving; meals use quantity multipliers
3. **Cascade Deletes** - Deleting meals/templates automatically removes related foods
4. **Single User** - No user_id needed in queries
5. **Timestamp-Based** - All date queries use `meal_time` for accuracy
6. **Immutable Templates** - Templates are snapshots; changing foods doesn't affect existing templates

## Troubleshooting

### Connection Issues

If you get connection errors:
1. Verify `.env` file has correct Supabase credentials
2. Check that your Supabase project is active
3. Ensure your IP is allowed in Supabase settings

### Database Errors

If queries fail:
1. Confirm all tables are created with the provided SQL schema
2. Check that foreign key relationships are properly set up
3. Verify cascade delete is enabled on junction tables

### Unit Conversion

All macro values are stored in grams. If you see unexpected values:
1. Check that you're using supported unit names
2. Remember calories default to "kcal"
3. All macro nutrients default to "g" (grams)

## Development

For detailed development guidelines, testing practices, and contributing instructions, see [DEVELOPMENT.md](DEVELOPMENT.md).

### Project Structure

```
NutriMCP/
├── mcp_server.py          # FastMCP app with all 14 MCP tools
├── database.py            # Supabase client and query functions
├── models.py              # Pydantic models with validation
├── migrations.py          # Database migration runner
├── config.py              # Environment configuration
├── migrations/            # SQL migration files
│   ├── README.md          # Migration documentation
│   ├── 000_migrations_table.sql
│   └── 001_initial_schema.sql
├── tests/                 # Test suite (TDD)
│   ├── conftest.py        # Shared test fixtures
│   ├── README.md          # Testing documentation
│   ├── unit/              # Unit tests
│   │   ├── test_models.py
│   │   └── test_database.py
│   ├── integration/       # Integration tests
│   │   └── test_mcp_tools.py
│   └── migrations/        # Migration tests
│       └── test_migrations.py
├── requirements.txt       # Python dependencies
├── pytest.ini             # Pytest configuration
├── schema.sql             # Combined schema (for manual setup)
├── .cursor/               # Cursor AI configuration
│   └── rules/             # Modular development rules (.mdc files)
├── .env.example           # Example environment file
├── .gitignore             # Git ignore rules
├── README.md              # Project overview (this file)
└── DEVELOPMENT.md         # Development guide and best practices
```

### Database Migrations

The project uses a simple migration system to manage schema changes:

**How it works:**
1. Migration files are stored in `migrations/` directory
2. Each migration is numbered (000, 001, 002, etc.)
3. On server startup, pending migrations are automatically applied
4. Applied migrations are tracked in the `schema_migrations` table

**Adding a new migration:**

1. Create a new file: `migrations/002_your_change_description.sql`
2. Write your SQL schema changes
3. Restart the server to apply automatically

**Example migration:**
```sql
-- migrations/002_add_water_tracking.sql
CREATE TABLE IF NOT EXISTS water_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    amount_ml INTEGER NOT NULL,
    logged_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

**Manual migration recording:**
If you apply migrations manually through Supabase SQL Editor, record them:
```sql
INSERT INTO schema_migrations (version, name) 
VALUES (2, 'add_water_tracking');
```

See `migrations/README.md` for more details.

### Testing

**Automated Test Suite**

The project follows Test-Driven Development (TDD) with comprehensive test coverage.

Run all tests:
```bash
pytest
```

Run tests with coverage report:
```bash
pytest --cov=. --cov-report=html
```

Test structure:
- `tests/unit/` - Unit tests for models and database operations (with mocks)
- `tests/integration/` - Integration tests for MCP tools end-to-end
- `tests/migrations/` - Migration idempotency and structure tests

See `tests/README.md` for detailed testing documentation and TDD workflow.

**Manual Integration Testing**

Test each MCP tool through your LLM interface:

1. Create user profile with goals
2. Add 3-5 custom foods
3. Log meals with multiple foods
4. Fetch meals for today
5. Get daily summary with goal progress
6. Edit a meal
7. Create a template from foods
8. Use template to log new meal
9. Delete test entries

## Future Enhancements (Phase 2+)

Potential features for future phases:
- Weekly/monthly summaries and trends
- Recipe management with ingredients
- Meal planning and scheduling
- Import from nutrition APIs (USDA, Nutritionix)
- Barcode scanning integration
- Water and supplement tracking
- Weight tracking and correlations
- Export data to CSV/JSON

## License

Personal project - use as you wish.

## Contributing

This is a personal project, but suggestions and improvements are welcome!

