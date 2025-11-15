"""
Unit tests for Pydantic models.
Tests validation, serialization, and unit conversion.
"""
import pytest
from pydantic import ValidationError
from models import (
    NutritionValue, FoodCreate, FoodSimpleCreate,
    MealFoodInput, MealCreate, UserProfileUpdate,
    Food, NutritionSummary, UNIT_CONVERSIONS
)


class TestNutritionValue:
    """Tests for NutritionValue model."""
    
    def test_nutrition_value_with_default_unit(self):
        """Test that NutritionValue uses default unit when not specified."""
        nv = NutritionValue(value=100)
        assert nv.value == 100
        assert nv.unit == "g"
    
    def test_nutrition_value_with_custom_unit(self):
        """Test that NutritionValue accepts custom unit."""
        nv = NutritionValue(value=50, unit="kg")
        assert nv.value == 50
        assert nv.unit == "kg"
    
    def test_nutrition_value_conversion_grams(self):
        """Test conversion to grams from various units."""
        # Test grams (base unit)
        assert NutritionValue(value=100, unit="g").to_standard_unit() == 100
        
        # Test kilograms
        assert NutritionValue(value=1, unit="kg").to_standard_unit() == 1000
        
        # Test milligrams
        assert NutritionValue(value=500, unit="mg").to_standard_unit() == 0.5
        
        # Test ounces
        nv_oz = NutritionValue(value=1, unit="oz").to_standard_unit()
        assert abs(nv_oz - 28.3495) < 0.001
    
    def test_nutrition_value_negative_fails(self):
        """Test that negative values are rejected."""
        with pytest.raises(ValidationError):
            NutritionValue(value=-10, unit="g")
    
    def test_nutrition_value_zero_fails(self):
        """Test that zero values are rejected."""
        with pytest.raises(ValidationError):
            NutritionValue(value=0, unit="g")


class TestFoodCreate:
    """Tests for FoodCreate model."""
    
    def test_food_create_with_full_data(self):
        """Test creating food with all nutritional data."""
        food_data = FoodCreate(
            name="Test Food",
            serving_size="100g",
            calories=NutritionValue(value=200, unit="kcal"),
            protein=NutritionValue(value=20, unit="g"),
            carbs=NutritionValue(value=30, unit="g"),
            fat=NutritionValue(value=10, unit="g"),
            fiber=NutritionValue(value=5, unit="g"),
            sugar=NutritionValue(value=2, unit="g"),
            saturated_fat=NutritionValue(value=3, unit="g")
        )
        
        assert food_data.name == "Test Food"
        assert food_data.serving_size == "100g"
        assert food_data.calories.value == 200
    
    def test_food_create_with_minimal_data(self):
        """Test creating food with only required fields."""
        food_data = FoodCreate(
            name="Minimal Food",
            serving_size="1 serving"
        )
        
        assert food_data.name == "Minimal Food"
        assert food_data.calories is None
        assert food_data.protein is None
    
    def test_food_create_empty_name_fails(self):
        """Test that empty food name is rejected."""
        with pytest.raises(ValidationError):
            FoodCreate(name="", serving_size="100g")
    
    def test_food_create_long_name_fails(self):
        """Test that excessively long food name is rejected."""
        with pytest.raises(ValidationError):
            FoodCreate(name="x" * 201, serving_size="100g")


class TestFoodSimpleCreate:
    """Tests for FoodSimpleCreate model."""
    
    def test_food_simple_create_with_numeric_values(self):
        """Test creating food with simple numeric values."""
        food_data = FoodSimpleCreate(
            name="Simple Food",
            serving_size="100g",
            calories=150.0,
            protein=25.0,
            carbs=10.0,
            fat=5.0
        )
        
        assert food_data.name == "Simple Food"
        assert food_data.calories == 150.0
        assert food_data.protein == 25.0


class TestMealFoodInput:
    """Tests for MealFoodInput model."""
    
    def test_meal_food_input_valid(self):
        """Test creating valid meal food input."""
        mfi = MealFoodInput(food_id="food-123", quantity=2.5)
        assert mfi.food_id == "food-123"
        assert mfi.quantity == 2.5
    
    def test_meal_food_input_negative_quantity_fails(self):
        """Test that negative quantity is rejected."""
        with pytest.raises(ValidationError):
            MealFoodInput(food_id="food-123", quantity=-1)
    
    def test_meal_food_input_zero_quantity_fails(self):
        """Test that zero quantity is rejected."""
        with pytest.raises(ValidationError):
            MealFoodInput(food_id="food-123", quantity=0)


class TestMealCreate:
    """Tests for MealCreate model."""
    
    def test_meal_create_with_full_data(self):
        """Test creating meal with all fields."""
        from datetime import datetime
        
        meal_data = MealCreate(
            meal_name="Breakfast",
            meal_time=datetime.now(),
            foods=[
                MealFoodInput(food_id="food-1", quantity=1),
                MealFoodInput(food_id="food-2", quantity=2)
            ],
            notes="Good meal"
        )
        
        assert meal_data.meal_name == "Breakfast"
        assert len(meal_data.foods) == 2
        assert meal_data.notes == "Good meal"
    
    def test_meal_create_defaults_meal_time(self):
        """Test that meal_time defaults to None when not provided."""
        meal_data = MealCreate(
            meal_name="Lunch",
            foods=[MealFoodInput(food_id="food-1", quantity=1)]
        )
        
        assert meal_data.meal_time is None
    
    def test_meal_create_empty_foods_fails(self):
        """Test that meal with no foods is rejected."""
        with pytest.raises(ValidationError):
            MealCreate(
                meal_name="Empty Meal",
                foods=[]
            )


class TestUserProfileUpdate:
    """Tests for UserProfileUpdate model."""
    
    def test_user_profile_update_all_fields(self):
        """Test updating all profile fields."""
        update = UserProfileUpdate(
            name="John Doe",
            daily_calorie_goal=2500,
            daily_protein_goal=180,
            daily_carbs_goal=250,
            daily_fat_goal=70
        )
        
        assert update.name == "John Doe"
        assert update.daily_calorie_goal == 2500
    
    def test_user_profile_update_partial(self):
        """Test updating only some fields."""
        update = UserProfileUpdate(
            daily_calorie_goal=2000
        )
        
        assert update.daily_calorie_goal == 2000
        assert update.name is None
    
    def test_user_profile_negative_goals_fail(self):
        """Test that negative nutrition goals are rejected."""
        with pytest.raises(ValidationError):
            UserProfileUpdate(daily_calorie_goal=-100)


class TestNutritionSummary:
    """Tests for NutritionSummary model."""
    
    def test_nutrition_summary_defaults(self):
        """Test nutrition summary with default values."""
        summary = NutritionSummary(date="2024-01-01")
        
        assert summary.total_calories == 0.0
        assert summary.total_protein == 0.0
        assert summary.meal_count == 0
        assert summary.date == "2024-01-01"
    
    def test_calculate_goal_progress_with_goals(self, sample_user_profile):
        """Test goal progress calculation when goals are set."""
        summary = NutritionSummary(
            date="2024-01-01",
            total_calories=1500,
            total_protein=120,
            total_carbs=150,
            total_fat=50,
            goals=sample_user_profile
        )
        
        progress = summary.calculate_goal_progress()
        
        assert "calories" in progress
        assert progress["calories"]["current"] == 1500
        assert progress["calories"]["goal"] == 2000
        assert progress["calories"]["percentage"] == 75.0
        
        assert "protein" in progress
        assert progress["protein"]["current"] == 120
        assert progress["protein"]["percentage"] == 80.0
    
    def test_calculate_goal_progress_without_goals(self):
        """Test goal progress when no goals are set."""
        summary = NutritionSummary(
            date="2024-01-01",
            total_calories=1500
        )
        
        progress = summary.calculate_goal_progress()
        assert progress == {}

