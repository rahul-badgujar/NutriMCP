"""
Pytest configuration and shared fixtures for NutriMCP tests.
"""
import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime, date
from models import Food, Meal, MealFood, UserProfile


@pytest.fixture
def mock_supabase_client():
    """Mock Supabase client for testing."""
    mock_client = Mock()
    mock_client.table = Mock()
    mock_client.postgrest = Mock()
    return mock_client


@pytest.fixture
def sample_food():
    """Sample food object for testing."""
    return Food(
        id="food-123",
        name="Grilled Chicken Breast",
        serving_size="100g",
        calories=165.0,
        protein=31.0,
        carbs=0.0,
        fat=3.6,
        fiber=0.0,
        sugar=0.0,
        saturated_fat=1.0,
        created_at=datetime.now()
    )


@pytest.fixture
def sample_food_2():
    """Another sample food for testing multiple foods."""
    return Food(
        id="food-456",
        name="Brown Rice",
        serving_size="100g",
        calories=112.0,
        protein=2.6,
        carbs=23.5,
        fat=0.9,
        fiber=1.8,
        sugar=0.3,
        saturated_fat=0.2,
        created_at=datetime.now()
    )


@pytest.fixture
def sample_meal_food(sample_food):
    """Sample meal food entry."""
    return MealFood(
        food=sample_food,
        quantity=1.5
    )


@pytest.fixture
def sample_meal(sample_meal_food):
    """Sample meal object for testing."""
    return Meal(
        id="meal-789",
        meal_name="Lunch",
        meal_time=datetime.now(),
        notes="Post-workout meal",
        foods=[sample_meal_food],
        created_at=datetime.now()
    )


@pytest.fixture
def sample_user_profile():
    """Sample user profile for testing."""
    return UserProfile(
        id="user-001",
        name="Test User",
        daily_calorie_goal=2000,
        daily_protein_goal=150,
        daily_carbs_goal=200,
        daily_fat_goal=65,
        created_at=datetime.now()
    )


@pytest.fixture
def mock_database(mock_supabase_client):
    """Mock database instance for testing."""
    from database import Database
    db = Database.__new__(Database)
    db.client = mock_supabase_client
    return db

