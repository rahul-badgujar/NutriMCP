# NutriMCP Development Guide

This guide covers development practices, testing, and contributing to NutriMCP.

## Quick Start for Developers

### 1. Environment Setup

**With UV (Recommended):**
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS/Linux
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows

# Clone the repository
git clone <your-repo>
cd NutriMCP

# Install all dependencies (creates .venv automatically)
uv sync --all-extras

# Set up environment variables
cp .env.example .env
# Edit .env with your Supabase credentials (or use system env vars)
```

**Alternative with pip/venv:**
```bash
git clone <your-repo>
cd NutriMCP

python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt

cp .env.example .env
```

📚 **See [UV_SETUP.md](UV_SETUP.md) for complete uv documentation**

### 2. Supabase Setup

1. Create account at [supabase.com](https://supabase.com)
2. Create new project
3. Copy URL and anon key to `.env`
4. Run migrations manually in SQL Editor (see `migrations/` directory)

### 3. Verify Setup

**With UV:**
```bash
# Run tests to verify everything works
uv run pytest

# Check code quality
uv run pytest --cov=. --cov-report=term-missing
```

**With pip/venv:**
```bash
pytest
pytest --cov=. --cov-report=term-missing
```

## Development Workflow

### Following TDD (Test-Driven Development)

NutriMCP follows strict TDD practices. **Always write tests before implementation.**

#### Step 1: Red - Write Failing Test

```python
# tests/unit/test_new_feature.py
def test_new_feature_does_something():
    """Test that new feature produces expected result."""
    # Arrange
    input_data = {"test": "data"}
    
    # Act
    result = new_feature(input_data)
    
    # Assert
    assert result == expected_output
```

Run test (it should fail):
```bash
pytest tests/unit/test_new_feature.py -v
```

#### Step 2: Green - Make Test Pass

```python
# Your implementation file
def new_feature(input_data):
    # Minimal implementation to pass test
    return expected_output
```

Run test (it should pass):
```bash
pytest tests/unit/test_new_feature.py -v
```

#### Step 3: Refactor - Improve Code

```python
def new_feature(input_data):
    """
    Improved implementation with better structure.
    
    Args:
        input_data: Description of input
        
    Returns:
        Description of output
    """
    # Clean, well-structured implementation
    validated_input = validate(input_data)
    result = process(validated_input)
    return result
```

Run tests again to ensure nothing broke:
```bash
pytest tests/unit/test_new_feature.py -v
```

### Code Review Checklist

Before committing any code, verify:

- [ ] All tests pass (`pytest`)
- [ ] Code coverage ≥ 80% (`pytest --cov`)
- [ ] No linter errors (`read_lints` in Cursor)
- [ ] All functions have type hints
- [ ] All public functions have docstrings
- [ ] Follows SOLID principles
- [ ] No hardcoded values
- [ ] Error handling in place
- [ ] Migration file created (if schema changed)

## Project Architecture

### Separation of Concerns

```
LLM Request
    ↓
MCP Tool (mcp_server.py)
    ↓
Input Validation (models.py)
    ↓
Database Layer (database.py)
    ↓
Supabase Client (config.py)
    ↓
PostgreSQL Database
```

### Module Responsibilities

| Module | Responsibility | Testing Strategy |
|--------|---------------|------------------|
| `config.py` | Environment configuration | Skip (simple config) |
| `models.py` | Data validation, serialization | 100% unit tests |
| `database.py` | Database operations | 90% unit tests (mocked) |
| `mcp_server.py` | MCP tool definitions | 90% integration tests |
| `migrations.py` | Schema migrations | 80% unit tests |

### Data Flow Example

```python
# 1. LLM calls MCP tool
create_food(
    name="Chicken",
    serving_size="100g",
    protein=31.0,
    macro_unit="g"
)

# 2. MCP tool validates with Pydantic
food_data = FoodCreate(
    name="Chicken",
    serving_size="100g",
    protein=NutritionValue(value=31.0, unit="g")
)

# 3. Database converts units and stores
db.create_food(food_data)  # Stores 31.0g in standard units

# 4. Returns structured response
{
    "success": True,
    "food": {...},
    "message": "Food 'Chicken' created successfully"
}
```

## SOLID Principles in Practice

### Single Responsibility Principle (SRP)

❌ **Bad**: Function does multiple things
```python
def create_and_log_food(name, serving_size, calories):
    # Validates input
    if not name:
        raise ValueError("Name required")
    
    # Creates food
    food = db.insert_food(name, serving_size, calories)
    
    # Logs event
    logger.info(f"Created {name}")
    
    # Sends notification
    send_email(f"New food: {name}")
    
    return food
```

✅ **Good**: Each function has one responsibility
```python
def create_food(food_data: FoodCreate) -> Food:
    """Create food in database."""
    return db.create_food(food_data)

def log_food_creation(food: Food) -> None:
    """Log food creation event."""
    logger.info(f"Created {food.name}")

def notify_food_creation(food: Food) -> None:
    """Send notification about new food."""
    send_email(f"New food: {food.name}")
```

### Open/Closed Principle (OCP)

❌ **Bad**: Modifying existing code for new units
```python
def convert_to_grams(value, unit):
    if unit == "kg":
        return value * 1000
    elif unit == "lb":
        return value * 453.592
    # Have to modify this function for each new unit
```

✅ **Good**: Extend through configuration
```python
UNIT_CONVERSIONS = {
    "kg": 1000,
    "lb": 453.592,
    # Add new units here without changing code
}

def convert_to_grams(value, unit):
    return value * UNIT_CONVERSIONS.get(unit, 1.0)
```

### Dependency Inversion Principle (DIP)

❌ **Bad**: Depends on concrete implementation
```python
def create_meal(meal_name, foods):
    # Directly depends on Supabase
    supabase = create_client(URL, KEY)
    result = supabase.table("meals").insert(...)
```

✅ **Good**: Depends on abstraction
```python
def create_meal(meal_data: MealCreate) -> Meal:
    # Depends on database interface
    return db.create_meal(meal_data)
```

## Testing Strategies

### Unit Tests - Test in Isolation

```python
def test_nutrition_value_converts_kilograms_to_grams():
    """Test unit conversion for kilograms."""
    # No external dependencies
    nv = NutritionValue(value=2, unit="kg")
    result = nv.to_standard_unit()
    
    assert result == 2000  # 2kg = 2000g
```

### Integration Tests - Test Complete Flow

```python
@patch('mcp_server.db')
def test_create_food_end_to_end(mock_db):
    """Test creating food through MCP tool."""
    from mcp_server import create_food
    
    # Mock database layer
    mock_db.create_food.return_value = Food(...)
    
    # Call MCP tool
    result = create_food(name="Test", serving_size="100g")
    
    # Verify complete flow
    assert result["success"] is True
    mock_db.create_food.assert_called_once()
```

### Fixtures - Reusable Test Data

```python
@pytest.fixture
def sample_food():
    """Reusable food object for tests."""
    return Food(
        id="food-123",
        name="Test Food",
        serving_size="100g",
        calories=200.0,
        protein=25.0,
        carbs=30.0,
        fat=10.0,
        ...
    )

def test_with_fixture(sample_food):
    """Use fixture in test."""
    assert sample_food.name == "Test Food"
```

## Common Development Tasks

### Adding a New MCP Tool

1. **Write test first** (`tests/integration/test_mcp_tools.py`)
2. **Create Pydantic model** if needed (`models.py`)
3. **Add database method** if needed (`database.py`)
4. **Implement MCP tool** (`mcp_server.py`)
5. **Run tests** to verify
6. **Update README** with tool documentation

### Adding a New Model Field

1. **Write test** for validation (`tests/unit/test_models.py`)
2. **Update Pydantic model** (`models.py`)
3. **Create migration** (`migrations/00X_add_field.sql`)
4. **Update database methods** (`database.py`)
5. **Run tests**
6. **Update documentation**

### Creating a Database Migration

1. **Create file**: `migrations/00X_description.sql`
2. **Write SQL** with `IF NOT EXISTS` for idempotency
3. **Test migration** on development database
4. **Document migration** in `migrations/README.md`
5. **Restart server** to apply automatically

## Code Style Guidelines

### Naming Conventions

```python
# Functions and variables: snake_case
def calculate_total_nutrition():
    meal_count = 5
    
# Classes: PascalCase
class FoodCreate:
    pass

# Constants: UPPER_SNAKE_CASE
MAX_RETRIES = 3
UNIT_CONVERSIONS = {...}

# Private: Leading underscore
def _internal_helper():
    pass
```

### Type Hints

Always use type hints:

```python
from typing import Optional, List

def create_food(food_data: FoodCreate) -> Food:
    """Type hints on all parameters and return values."""
    pass

def get_meals(
    start_date: Optional[datetime] = None,
    limit: Optional[int] = None
) -> List[Meal]:
    """Optional parameters use Optional[Type]."""
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def complex_function(param1: str, param2: int) -> dict:
    """
    One-line summary of what function does.
    
    Longer description if needed, explaining behavior,
    edge cases, and any important details.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Dictionary with keys 'success', 'data', 'error'
        
    Raises:
        ValueError: If param1 is empty
        DatabaseError: If database operation fails
    """
    pass
```

## Debugging Tips

### Running Specific Tests

```bash
# Single test file
pytest tests/unit/test_models.py

# Single test class
pytest tests/unit/test_models.py::TestNutritionValue

# Single test function
pytest tests/unit/test_models.py::TestNutritionValue::test_conversion

# With verbose output
pytest tests/unit/test_models.py -v

# With print statements
pytest tests/unit/test_models.py -s
```

### Checking Code Coverage

```bash
# Terminal report
pytest --cov=. --cov-report=term-missing

# HTML report (detailed)
pytest --cov=. --cov-report=html
# Open htmlcov/index.html in browser

# Focus on specific module
pytest --cov=models --cov-report=term-missing tests/unit/test_models.py
```

### Using pytest debugger

```python
def test_something():
    """Test with breakpoint."""
    result = function_under_test()
    
    # Set breakpoint
    import pdb; pdb.set_trace()
    
    assert result == expected
```

Run with:
```bash
pytest tests/unit/test_file.py -s
```

## Contributing Guidelines

### Git Workflow

1. **Create feature branch**
   ```bash
   git checkout -b feature/new-feature-name
   ```

2. **Write tests first** (TDD)
3. **Implement feature**
4. **Run tests and checks**
   ```bash
   pytest
   pytest --cov=. --cov-report=term-missing
   ```

5. **Commit with descriptive message**
   ```bash
   git add .
   git commit -m "feat(meals): add meal editing functionality

   - Add edit_meal MCP tool
   - Add MealUpdate model
   - Add database update method
   - Add integration tests
   
   Closes #42"
   ```

6. **Push and create pull request**
   ```bash
   git push origin feature/new-feature-name
   ```

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(database): add meal template support
fix(models): correct unit conversion for ounces
docs(readme): update installation instructions
test(integration): add tests for daily summary
refactor(database): simplify query structure
```

## Resources

- [Project README](README.md) - Overview and setup
- [Testing Guide](tests/README.md) - Detailed testing documentation
- [Migration Guide](migrations/README.md) - Database migration details
- [Cursor Rules](.cursor/rules/README.md) - Modular development standards and practices

## Getting Help

- Check existing tests for examples
- Review `.cursor/rules/` for coding standards
- Follow TDD workflow: Red → Green → Refactor
- Keep functions small and focused
- Write descriptive test names
- Mock external dependencies
- Maintain 80%+ test coverage

