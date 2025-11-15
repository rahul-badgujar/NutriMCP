"""
Integration tests for MCP tools.
Tests the complete flow from MCP tool call to database and back.

Note: These tests require either a test Supabase instance or
extensive mocking of the database layer.
"""
import pytest
from unittest.mock import Mock, patch
from datetime import datetime


class TestFoodMCPTools:
    """Integration tests for food management MCP tools."""
    
    @patch('mcp_server.db')
    def test_create_food_success(self, mock_db):
        """Test creating food through MCP tool returns success."""
        from mcp_server import create_food
        from models import Food
        
        # Arrange
        mock_food = Food(
            id="food-123",
            name="Test Food",
            serving_size="100g",
            calories=200.0,
            protein=25.0,
            carbs=30.0,
            fat=10.0,
            fiber=5.0,
            sugar=2.0,
            saturated_fat=3.0,
            created_at=datetime.now()
        )
        mock_db.create_food.return_value = mock_food
        
        # Act
        result = create_food(
            name="Test Food",
            serving_size="100g",
            calories=200.0,
            protein=25.0,
            carbs=30.0,
            fat=10.0,
            fiber=5.0,
            sugar=2.0,
            saturated_fat=3.0
        )
        
        # Assert
        assert result["success"] is True
        assert result["food"]["name"] == "Test Food"
        assert "message" in result
    
    @patch('mcp_server.db')
    def test_create_food_error_handling(self, mock_db):
        """Test food creation handles errors gracefully."""
        from mcp_server import create_food
        
        # Arrange
        mock_db.create_food.side_effect = Exception("Database error")
        
        # Act
        result = create_food(
            name="Test Food",
            serving_size="100g",
            calories=200.0
        )
        
        # Assert
        assert result["success"] is False
        assert "error" in result
    
    @patch('mcp_server.db')
    def test_list_foods_success(self, mock_db):
        """Test listing foods through MCP tool."""
        from mcp_server import list_foods
        from models import Food
        
        # Arrange
        mock_foods = [
            Food(
                id="food-1",
                name="Food 1",
                serving_size="100g",
                calories=100.0,
                protein=10.0,
                carbs=15.0,
                fat=5.0,
                fiber=None,
                sugar=None,
                saturated_fat=None,
                created_at=datetime.now()
            ),
            Food(
                id="food-2",
                name="Food 2",
                serving_size="100g",
                calories=150.0,
                protein=15.0,
                carbs=20.0,
                fat=7.0,
                fiber=None,
                sugar=None,
                saturated_fat=None,
                created_at=datetime.now()
            )
        ]
        mock_db.list_foods.return_value = mock_foods
        
        # Act
        result = list_foods()
        
        # Assert
        assert result["success"] is True
        assert result["count"] == 2
        assert len(result["foods"]) == 2


class TestMealMCPTools:
    """Integration tests for meal management MCP tools."""
    
    @patch('mcp_server.db')
    def test_log_meal_success(self, mock_db):
        """Test logging meal through MCP tool."""
        from mcp_server import log_meal
        from models import Meal, MealFood, Food
        
        # Arrange
        mock_food = Food(
            id="food-123",
            name="Test Food",
            serving_size="100g",
            calories=200.0,
            protein=25.0,
            carbs=30.0,
            fat=10.0,
            fiber=5.0,
            sugar=2.0,
            saturated_fat=3.0,
            created_at=datetime.now()
        )
        
        mock_meal = Meal(
            id="meal-789",
            meal_name="Breakfast",
            meal_time=datetime.now(),
            notes="Test meal",
            foods=[MealFood(food=mock_food, quantity=1.5)],
            created_at=datetime.now()
        )
        mock_db.create_meal.return_value = mock_meal
        
        # Act
        result = log_meal(
            meal_name="Breakfast",
            foods=[{"food_id": "food-123", "quantity": 1.5}],
            notes="Test meal"
        )
        
        # Assert
        assert result["success"] is True
        assert result["meal"]["meal_name"] == "Breakfast"
        assert "nutrition_totals" in result
        assert result["nutrition_totals"]["calories"] == 300.0  # 200 * 1.5
    
    @patch('mcp_server.db')
    def test_get_daily_summary_success(self, mock_db):
        """Test getting daily summary through MCP tool."""
        from mcp_server import get_daily_summary
        from models import NutritionSummary, UserProfile
        
        # Arrange
        mock_profile = UserProfile(
            id="user-001",
            name="Test User",
            daily_calorie_goal=2000,
            daily_protein_goal=150,
            daily_carbs_goal=200,
            daily_fat_goal=65,
            created_at=datetime.now()
        )
        
        mock_summary = NutritionSummary(
            total_calories=1500.0,
            total_protein=120.0,
            total_carbs=150.0,
            total_fat=50.0,
            total_fiber=25.0,
            total_sugar=10.0,
            total_saturated_fat=15.0,
            meal_count=3,
            date="2024-01-01",
            goals=mock_profile
        )
        mock_db.get_daily_summary.return_value = mock_summary
        
        # Act
        result = get_daily_summary(target_date="2024-01-01")
        
        # Assert
        assert result["success"] is True
        assert result["summary"]["total_calories"] == 1500.0
        assert result["summary"]["meal_count"] == 3
        assert "goal_progress" in result["summary"]


class TestUserProfileMCPTools:
    """Integration tests for user profile MCP tools."""
    
    @patch('mcp_server.db')
    def test_update_user_profile_success(self, mock_db):
        """Test updating user profile through MCP tool."""
        from mcp_server import update_user_profile
        from models import UserProfile
        
        # Arrange
        mock_profile = UserProfile(
            id="user-001",
            name="John Doe",
            daily_calorie_goal=2500,
            daily_protein_goal=180,
            daily_carbs_goal=250,
            daily_fat_goal=70,
            created_at=datetime.now()
        )
        mock_db.update_user_profile.return_value = mock_profile
        
        # Act
        result = update_user_profile(
            name="John Doe",
            daily_calorie_goal=2500,
            daily_protein_goal=180
        )
        
        # Assert
        assert result["success"] is True
        assert result["profile"]["name"] == "John Doe"
        assert result["profile"]["daily_calorie_goal"] == 2500
    
    @patch('mcp_server.db')
    def test_get_user_profile_not_found(self, mock_db):
        """Test getting profile when none exists."""
        from mcp_server import get_user_profile
        
        # Arrange
        mock_db.get_user_profile.return_value = None
        
        # Act
        result = get_user_profile()
        
        # Assert
        assert result["success"] is True
        assert result["profile"] is None
        assert "message" in result

