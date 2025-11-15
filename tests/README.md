# NutriMCP Test Suite

This directory contains the test suite for NutriMCP, following Test-Driven Development (TDD) principles.

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and test configuration
├── unit/                    # Unit tests (isolated, mocked dependencies)
│   ├── test_models.py       # Tests for Pydantic models and validation
│   └── test_database.py     # Tests for database operations (mocked)
├── integration/             # Integration tests (end-to-end workflows)
│   └── test_mcp_tools.py    # Tests for MCP tools with mocked database
└── migrations/              # Migration-specific tests
    └── test_migrations.py   # Tests for migration idempotency
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Specific test file
pytest tests/unit/test_models.py

# Specific test function
pytest tests/unit/test_models.py::TestNutritionValue::test_nutrition_value_conversion_grams
```

### With Coverage Report
```bash
# Terminal report
pytest --cov=. --cov-report=term-missing

# HTML report (opens in browser)
pytest --cov=. --cov-report=html
open htmlcov/index.html  # or start htmlcov/index.html on Windows
```

### Verbose Output
```bash
pytest -v
```

### Show Print Statements
```bash
pytest -s
```

## Test-Driven Development (TDD) Workflow

### 1. Red Phase - Write Failing Test
```python
def test_create_food_with_negative_calories_fails():
    """Test that negative calories are rejected."""
    with pytest.raises(ValidationError):
        FoodCreate(
            name="Invalid Food",
            serving_size="100g",
            calories=NutritionValue(value=-100, unit="kcal")
        )
```

### 2. Green Phase - Make Test Pass
```python
class NutritionValue(BaseModel):
    value: float = Field(gt=0)  # Add validation
    unit: Optional[str] = "g"
```

### 3. Refactor Phase - Improve Code
```python
class NutritionValue(BaseModel):
    """A nutrition value with unit validation."""
    value: float = Field(gt=0, description="Must be positive")
    unit: Optional[str] = Field(default="g", description="Unit of measurement")
```

## Writing Tests

### Test Naming Convention
```python
def test_<function>_<scenario>_<expected_result>():
    """Descriptive docstring explaining what is tested."""
    pass
```

Examples:
- `test_create_food_with_valid_data_returns_food_object`
- `test_meal_create_empty_foods_fails`
- `test_nutrition_value_negative_fails`

### Test Structure (Arrange-Act-Assert)
```python
def test_create_food_success():
    """Test creating food with valid data returns food object."""
    # Arrange - Set up test data
    food_data = FoodCreate(
        name="Test Food",
        serving_size="100g",
        calories=NutritionValue(value=200, unit="kcal")
    )
    
    # Act - Call the function
    result = create_food(food_data)
    
    # Assert - Verify the result
    assert result.name == "Test Food"
    assert result.calories == 200.0
```

### Using Fixtures
```python
def test_meal_with_foods(sample_food, sample_food_2):
    """Test creating meal with multiple foods from fixtures."""
    meal_data = MealCreate(
        meal_name="Lunch",
        foods=[
            MealFoodInput(food_id=sample_food.id, quantity=1),
            MealFoodInput(food_id=sample_food_2.id, quantity=2)
        ]
    )
    # ... rest of test
```

### Mocking External Dependencies
```python
@patch('mcp_server.db')
def test_create_food_mcp_tool(mock_db):
    """Test food creation MCP tool with mocked database."""
    from mcp_server import create_food
    
    # Arrange
    mock_db.create_food.return_value = Food(...)
    
    # Act
    result = create_food(name="Test", serving_size="100g")
    
    # Assert
    assert result["success"] is True
    mock_db.create_food.assert_called_once()
```

## Test Coverage Goals

| Component | Target Coverage | Current Status |
|-----------|----------------|----------------|
| models.py | 100% | ✅ |
| database.py | 90% | 🟡 |
| mcp_server.py | 90% | 🟡 |
| config.py | N/A | ⏭️ |
| migrations.py | 80% | 🔴 |

Legend:
- ✅ Target met
- 🟡 In progress
- 🔴 Not started
- ⏭️ Skipped (simple configuration)

## Common Test Patterns

### Testing Validation Errors
```python
def test_invalid_input_raises_validation_error():
    """Test that invalid input raises ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        FoodCreate(name="", serving_size="100g")
    
    # Optionally check error details
    assert "name" in str(exc_info.value)
```

### Testing Database Operations with Mocks
```python
def test_database_operation(mock_database):
    """Test database operation with mocked Supabase client."""
    # Setup mock response
    mock_response = Mock()
    mock_response.data = [{"id": "123", "name": "Test"}]
    mock_database.client.table.return_value.select.return_value.execute.return_value = mock_response
    
    # Call function
    result = mock_database.get_food("123")
    
    # Verify
    assert result.id == "123"
    mock_database.client.table.assert_called_with("foods")
```

### Testing Async Functions
```python
@pytest.mark.asyncio
async def test_async_function():
    """Test async function."""
    result = await async_function()
    assert result is not None
```

## Continuous Integration

Tests should be run automatically on:
- Every commit (pre-commit hook)
- Every pull request
- Before deployment

## Troubleshooting

### Tests Failing Due to Missing Dependencies
```bash
pip install -r requirements.txt
```

### Import Errors
Make sure you're running pytest from the project root:
```bash
cd /path/to/NutriMCP
pytest
```

### Mock Not Working
Check that you're patching the correct import path:
```python
# Patch where it's used, not where it's defined
@patch('mcp_server.db')  # Correct
@patch('database.db')     # Incorrect
```

### Coverage Not Accurate
Clear pytest cache and run fresh:
```bash
pytest --cache-clear
rm -rf .pytest_cache htmlcov .coverage
pytest --cov=. --cov-report=html
```

## Best Practices

1. **Write tests first** - Follow TDD: Red → Green → Refactor
2. **Test one thing** - Each test should verify one specific behavior
3. **Use descriptive names** - Test names should read like documentation
4. **Keep tests independent** - Tests should not depend on each other
5. **Use fixtures** - Reuse test data across multiple tests
6. **Mock external dependencies** - Unit tests should not hit real database
7. **Test edge cases** - Don't just test the happy path
8. **Maintain tests** - Update tests when code changes
9. **Achieve good coverage** - Aim for 80%+ coverage
10. **Make tests fast** - Unit tests should run in milliseconds

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Python Mocking Guide](https://docs.python.org/3/library/unittest.mock.html)
- [TDD Best Practices](https://testdriven.io/blog/modern-tdd/)

