"""
Unit tests for database operations.
Uses mocked Supabase client to test database layer in isolation.
"""
import pytest
from unittest.mock import Mock, MagicMock, call
from datetime import datetime, date
from database import Database
from models import (
    FoodCreate, FoodSimpleCreate, NutritionValue,
    MealCreate, MealUpdate, MealFoodInput,
    UserProfileUpdate, Food
)


class TestDatabaseFoodOperations:
    """Tests for food-related database operations."""
    
    def test_create_food_with_unit_conversion(self, mock_database):
        """Test creating food with unit conversion."""
        # Arrange
        food_data = FoodCreate(
            name="Test Food",
            serving_size="100g",
            calories=NutritionValue(value=200, unit="kcal"),
            protein=NutritionValue(value=1, unit="kg")  # Should convert to 1000g
        )
        
        mock_response = Mock()
        mock_response.data = [{
            "id": "food-123",
            "name": "Test Food",
            "serving_size": "100g",
            "calories": 200,
            "protein": 1000,  # Converted
            "carbs": None,
            "fat": None,
            "fiber": None,
            "sugar": None,
            "saturated_fat": None,
            "created_at": datetime.now().isoformat()
        }]
        
        mock_database.client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.create_food(food_data)
        
        # Assert
        assert result.name == "Test Food"
        assert result.protein == 1000  # Converted from 1kg
        mock_database.client.table.assert_called_with("foods")
    
    def test_create_food_simple(self, mock_database):
        """Test creating food with simple numeric values."""
        # Arrange
        food_data = FoodSimpleCreate(
            name="Simple Food",
            serving_size="100g",
            calories=150.0,
            protein=25.0
        )
        
        mock_response = Mock()
        mock_response.data = [{
            "id": "food-456",
            "name": "Simple Food",
            "serving_size": "100g",
            "calories": 150.0,
            "protein": 25.0,
            "carbs": None,
            "fat": None,
            "fiber": None,
            "sugar": None,
            "saturated_fat": None,
            "created_at": datetime.now().isoformat()
        }]
        
        mock_database.client.table.return_value.insert.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.create_food_simple(food_data)
        
        # Assert
        assert result.name == "Simple Food"
        assert result.calories == 150.0
    
    def test_get_food_found(self, mock_database, sample_food):
        """Test retrieving an existing food."""
        # Arrange
        mock_response = Mock()
        mock_response.data = [sample_food.model_dump()]
        
        mock_database.client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.get_food("food-123")
        
        # Assert
        assert result is not None
        assert result.id == "food-123"
        assert result.name == "Grilled Chicken Breast"
    
    def test_get_food_not_found(self, mock_database):
        """Test retrieving non-existent food returns None."""
        # Arrange
        mock_response = Mock()
        mock_response.data = []
        
        mock_database.client.table.return_value.select.return_value.eq.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.get_food("nonexistent")
        
        # Assert
        assert result is None
    
    def test_list_foods_without_search(self, mock_database, sample_food, sample_food_2):
        """Test listing all foods without search filter."""
        # Arrange
        mock_response = Mock()
        mock_response.data = [sample_food.model_dump(), sample_food_2.model_dump()]
        
        mock_database.client.table.return_value.select.return_value.order.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.list_foods()
        
        # Assert
        assert len(result) == 2
        assert result[0].name == "Grilled Chicken Breast"
        assert result[1].name == "Brown Rice"
    
    def test_delete_food_success(self, mock_database):
        """Test successfully deleting a food."""
        # Arrange
        mock_response = Mock()
        mock_response.data = [{"id": "food-123"}]
        
        mock_database.client.table.return_value.delete.return_value.eq.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.delete_food("food-123")
        
        # Assert
        assert result is True


class TestDatabaseMealOperations:
    """Tests for meal-related database operations."""
    
    def test_create_meal_with_default_time(self, mock_database, sample_food):
        """Test creating meal with default timestamp."""
        # Arrange
        meal_data = MealCreate(
            meal_name="Breakfast",
            foods=[MealFoodInput(food_id="food-123", quantity=1.5)]
        )
        
        # Mock meal creation
        meal_response = Mock()
        meal_response.data = [{
            "id": "meal-789",
            "meal_name": "Breakfast",
            "meal_time": datetime.now().isoformat(),
            "notes": None,
            "created_at": datetime.now().isoformat()
        }]
        
        # Mock meal foods insertion
        foods_response = Mock()
        foods_response.data = [{"id": "mf-1"}]
        
        # Mock get_meal
        get_meal_response = Mock()
        get_meal_response.data = [{
            "id": "meal-789",
            "meal_name": "Breakfast",
            "meal_time": datetime.now().isoformat(),
            "notes": None,
            "created_at": datetime.now().isoformat()
        }]
        
        meal_foods_response = Mock()
        meal_foods_response.data = [{
            "quantity": 1.5,
            "food_id": "food-123",
            "foods": sample_food.model_dump()
        }]
        
        mock_database.client.table.return_value.insert.return_value.execute.return_value = meal_response
        mock_database.client.table.return_value.select.return_value.eq.return_value.execute.side_effect = [
            get_meal_response,
            meal_foods_response
        ]
        
        # Act
        result = mock_database.create_meal(meal_data)
        
        # Assert
        assert result.meal_name == "Breakfast"
        assert len(result.foods) == 1
        assert result.foods[0].quantity == 1.5
    
    def test_delete_meal_success(self, mock_database):
        """Test successfully deleting a meal."""
        # Arrange
        mock_response = Mock()
        mock_response.data = [{"id": "meal-789"}]
        
        mock_database.client.table.return_value.delete.return_value.eq.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.delete_meal("meal-789")
        
        # Assert
        assert result is True


class TestDatabaseUserProfile:
    """Tests for user profile operations."""
    
    def test_get_user_profile_exists(self, mock_database, sample_user_profile):
        """Test retrieving existing user profile."""
        # Arrange
        mock_response = Mock()
        mock_response.data = [sample_user_profile.model_dump()]
        
        mock_database.client.table.return_value.select.return_value.limit.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.get_user_profile()
        
        # Assert
        assert result is not None
        assert result.name == "Test User"
        assert result.daily_calorie_goal == 2000
    
    def test_get_user_profile_not_exists(self, mock_database):
        """Test retrieving profile when none exists."""
        # Arrange
        mock_response = Mock()
        mock_response.data = []
        
        mock_database.client.table.return_value.select.return_value.limit.return_value.execute.return_value = mock_response
        
        # Act
        result = mock_database.get_user_profile()
        
        # Assert
        assert result is None
    
    def test_update_user_profile_creates_new(self, mock_database):
        """Test updating profile creates new one if doesn't exist."""
        # Arrange
        profile_update = UserProfileUpdate(
            name="New User",
            daily_calorie_goal=2500
        )
        
        # Mock get_user_profile returns None
        get_response = Mock()
        get_response.data = []
        
        # Mock insert
        insert_response = Mock()
        insert_response.data = [{
            "id": "user-001",
            "name": "New User",
            "daily_calorie_goal": 2500,
            "daily_protein_goal": None,
            "daily_carbs_goal": None,
            "daily_fat_goal": None,
            "created_at": datetime.now().isoformat()
        }]
        
        mock_database.client.table.return_value.select.return_value.limit.return_value.execute.return_value = get_response
        mock_database.client.table.return_value.insert.return_value.execute.return_value = insert_response
        
        # Act
        result = mock_database.update_user_profile(profile_update)
        
        # Assert
        assert result.name == "New User"
        assert result.daily_calorie_goal == 2500


class TestDatabaseNutritionSummary:
    """Tests for nutrition summary calculations."""
    
    def test_get_daily_summary_empty_day(self, mock_database):
        """Test getting summary for day with no meals."""
        # Arrange
        target = date(2024, 1, 1)
        
        # Mock empty meals
        meals_response = Mock()
        meals_response.data = []
        
        # Mock user profile
        profile_response = Mock()
        profile_response.data = []
        
        mock_database.client.table.return_value.select.return_value.order.return_value.gte.return_value.lte.return_value.execute.return_value = meals_response
        mock_database.client.table.return_value.select.return_value.limit.return_value.execute.return_value = profile_response
        
        # Act
        result = mock_database.get_daily_summary(target)
        
        # Assert
        assert result.total_calories == 0.0
        assert result.total_protein == 0.0
        assert result.meal_count == 0
        assert result.date == "2024-01-01"

