"""
Pydantic models for data validation and serialization.
All nutritional values are stored in standard international units:
- Calories: kcal
- Macros (protein, carbs, fat, fiber, sugar, saturated_fat): grams (g)
"""
from typing import Optional, List, Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


# Unit conversions for input handling
UNIT_CONVERSIONS = {
    # Weight units to grams
    "g": 1.0,
    "gram": 1.0,
    "grams": 1.0,
    "kg": 1000.0,
    "kilogram": 1000.0,
    "kilograms": 1000.0,
    "mg": 0.001,
    "milligram": 0.001,
    "milligrams": 0.001,
    "oz": 28.3495,
    "ounce": 28.3495,
    "ounces": 28.3495,
    "lb": 453.592,
    "pound": 453.592,
    "pounds": 453.592,
    # Calories (standard unit)
    "kcal": 1.0,
    "cal": 1.0,
    "calorie": 1.0,
    "calories": 1.0,
}


class NutritionValue(BaseModel):
    """A nutrition value with optional unit for input."""
    value: float = Field(gt=0, description="Numeric value (must be positive)")
    unit: Optional[str] = Field(default="g", description="Unit of measurement (default: g for macros, kcal for calories)")
    
    def to_standard_unit(self, default_unit: str = "g") -> float:
        """Convert to standard unit (grams for macros, kcal for calories)."""
        unit = (self.unit or default_unit).lower().strip()
        conversion = UNIT_CONVERSIONS.get(unit, 1.0)
        return self.value * conversion


class FoodCreate(BaseModel):
    """Input model for creating a custom food."""
    name: str = Field(min_length=1, max_length=200, description="Food name")
    serving_size: str = Field(min_length=1, max_length=100, description="Serving size description (e.g., '100g', '1 cup')")
    calories: Optional[NutritionValue] = Field(default=None, description="Calories with optional unit")
    protein: Optional[NutritionValue] = Field(default=None, description="Protein with optional unit")
    carbs: Optional[NutritionValue] = Field(default=None, description="Carbohydrates with optional unit")
    fat: Optional[NutritionValue] = Field(default=None, description="Fat with optional unit")
    fiber: Optional[NutritionValue] = Field(default=None, description="Fiber with optional unit")
    sugar: Optional[NutritionValue] = Field(default=None, description="Sugar with optional unit")
    saturated_fat: Optional[NutritionValue] = Field(default=None, description="Saturated fat with optional unit")


class FoodSimpleCreate(BaseModel):
    """Simplified input model for creating food with numeric values (assumes standard units)."""
    name: str = Field(min_length=1, max_length=200)
    serving_size: str = Field(min_length=1, max_length=100)
    calories: Optional[float] = Field(default=None, gt=0)
    protein: Optional[float] = Field(default=None, gt=0)
    carbs: Optional[float] = Field(default=None, gt=0)
    fat: Optional[float] = Field(default=None, gt=0)
    fiber: Optional[float] = Field(default=None, gt=0)
    sugar: Optional[float] = Field(default=None, gt=0)
    saturated_fat: Optional[float] = Field(default=None, gt=0)


class Food(BaseModel):
    """Database model for a food item."""
    id: str
    name: str
    serving_size: str
    calories: Optional[float] = None
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fat: Optional[float] = None
    fiber: Optional[float] = None
    sugar: Optional[float] = None
    saturated_fat: Optional[float] = None
    created_at: datetime


class MealFoodInput(BaseModel):
    """Input for adding a food to a meal."""
    food_id: str = Field(description="UUID of the food")
    quantity: float = Field(gt=0, description="Number of servings (must be positive)")


class MealCreate(BaseModel):
    """Input model for creating/logging a meal."""
    meal_name: str = Field(min_length=1, max_length=100, description="Meal name (e.g., 'Breakfast', 'Lunch')")
    meal_time: Optional[datetime] = Field(default=None, description="Meal timestamp (defaults to now)")
    foods: List[MealFoodInput] = Field(min_items=1, description="List of foods with quantities")
    notes: Optional[str] = Field(default=None, max_length=500, description="Optional notes")


class MealUpdate(BaseModel):
    """Input model for updating a meal."""
    meal_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    meal_time: Optional[datetime] = None
    foods: Optional[List[MealFoodInput]] = None
    notes: Optional[str] = Field(default=None, max_length=500)


class MealFood(BaseModel):
    """A food item within a meal with quantity."""
    food: Food
    quantity: float


class Meal(BaseModel):
    """Database model for a logged meal."""
    id: str
    meal_name: str
    meal_time: datetime
    notes: Optional[str] = None
    foods: List[MealFood]
    created_at: datetime


class MealTemplateCreate(BaseModel):
    """Input model for creating a meal template."""
    template_name: str = Field(min_length=1, max_length=100, description="Template name")
    foods: List[MealFoodInput] = Field(min_items=1, description="List of foods with quantities")


class MealTemplate(BaseModel):
    """Database model for a meal template."""
    id: str
    template_name: str
    foods: List[MealFood]
    created_at: datetime


class MealTemplateUse(BaseModel):
    """Input model for logging a meal from a template."""
    template_id: str = Field(description="UUID of the template")
    meal_name: str = Field(min_length=1, max_length=100, description="Name for the logged meal")
    meal_time: Optional[datetime] = Field(default=None, description="Meal timestamp (defaults to now)")
    notes: Optional[str] = Field(default=None, max_length=500, description="Optional notes")


class UserProfileUpdate(BaseModel):
    """Input model for updating user profile."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    daily_calorie_goal: Optional[int] = Field(default=None, gt=0)
    daily_protein_goal: Optional[int] = Field(default=None, gt=0)
    daily_carbs_goal: Optional[int] = Field(default=None, gt=0)
    daily_fat_goal: Optional[int] = Field(default=None, gt=0)


class UserProfile(BaseModel):
    """Database model for user profile."""
    id: str
    name: Optional[str] = None
    daily_calorie_goal: Optional[int] = None
    daily_protein_goal: Optional[int] = None
    daily_carbs_goal: Optional[int] = None
    daily_fat_goal: Optional[int] = None
    created_at: datetime


class NutritionSummary(BaseModel):
    """Aggregated nutrition data for a time period."""
    total_calories: float = 0.0
    total_protein: float = 0.0
    total_carbs: float = 0.0
    total_fat: float = 0.0
    total_fiber: float = 0.0
    total_sugar: float = 0.0
    total_saturated_fat: float = 0.0
    meal_count: int = 0
    date: str
    goals: Optional[UserProfile] = None
    
    def calculate_goal_progress(self) -> dict:
        """Calculate progress towards daily goals."""
        if not self.goals:
            return {}
        
        progress = {}
        if self.goals.daily_calorie_goal:
            progress["calories"] = {
                "current": round(self.total_calories, 1),
                "goal": self.goals.daily_calorie_goal,
                "percentage": round((self.total_calories / self.goals.daily_calorie_goal) * 100, 1)
            }
        if self.goals.daily_protein_goal:
            progress["protein"] = {
                "current": round(self.total_protein, 1),
                "goal": self.goals.daily_protein_goal,
                "percentage": round((self.total_protein / self.goals.daily_protein_goal) * 100, 1)
            }
        if self.goals.daily_carbs_goal:
            progress["carbs"] = {
                "current": round(self.total_carbs, 1),
                "goal": self.goals.daily_carbs_goal,
                "percentage": round((self.total_carbs / self.goals.daily_carbs_goal) * 100, 1)
            }
        if self.goals.daily_fat_goal:
            progress["fat"] = {
                "current": round(self.total_fat, 1),
                "goal": self.goals.daily_fat_goal,
                "percentage": round((self.total_fat / self.goals.daily_fat_goal) * 100, 1)
            }
        
        return progress

