"""
Database layer for NutriMCP using Supabase.
Handles all CRUD operations and data aggregation.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from supabase import create_client, Client
import config
from models import (
    Food, FoodCreate, FoodSimpleCreate, NutritionValue,
    Meal, MealFood, MealCreate, MealUpdate, MealFoodInput,
    MealTemplate, MealTemplateCreate, MealTemplateUse,
    UserProfile, UserProfileUpdate,
    NutritionSummary
)


class Database:
    """Database interface for Supabase operations."""
    
    def __init__(self):
        """Initialize Supabase client."""
        self.client: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
    
    # ============ FOOD OPERATIONS ============
    
    def create_food(self, food_data: FoodCreate) -> Food:
        """Create a new custom food with unit conversion."""
        # Convert nutrition values to standard units
        data = {
            "name": food_data.name,
            "serving_size": food_data.serving_size,
            "calories": food_data.calories.to_standard_unit("kcal") if food_data.calories else None,
            "protein": food_data.protein.to_standard_unit("g") if food_data.protein else None,
            "carbs": food_data.carbs.to_standard_unit("g") if food_data.carbs else None,
            "fat": food_data.fat.to_standard_unit("g") if food_data.fat else None,
            "fiber": food_data.fiber.to_standard_unit("g") if food_data.fiber else None,
            "sugar": food_data.sugar.to_standard_unit("g") if food_data.sugar else None,
            "saturated_fat": food_data.saturated_fat.to_standard_unit("g") if food_data.saturated_fat else None,
        }
        
        result = self.client.table("foods").insert(data).execute()
        
        if not result.data:
            raise Exception("Failed to create food")
        
        return Food(**result.data[0])
    
    def create_food_simple(self, food_data: FoodSimpleCreate) -> Food:
        """Create a new custom food with simple numeric values (standard units assumed)."""
        data = food_data.model_dump()
        result = self.client.table("foods").insert(data).execute()
        
        if not result.data:
            raise Exception("Failed to create food")
        
        return Food(**result.data[0])
    
    def get_food(self, food_id: str) -> Optional[Food]:
        """Get a food by ID."""
        result = self.client.table("foods").select("*").eq("id", food_id).execute()
        
        if not result.data:
            return None
        
        return Food(**result.data[0])
    
    def list_foods(self, search: Optional[str] = None) -> List[Food]:
        """List all foods, optionally filtered by search term."""
        query = self.client.table("foods").select("*").order("name")
        
        if search:
            query = query.ilike("name", f"%{search}%")
        
        result = query.execute()
        return [Food(**food) for food in result.data]
    
    def delete_food(self, food_id: str) -> bool:
        """Delete a food by ID."""
        result = self.client.table("foods").delete().eq("id", food_id).execute()
        return len(result.data) > 0
    
    # ============ MEAL OPERATIONS ============
    
    def create_meal(self, meal_data: MealCreate) -> Meal:
        """Create a new meal entry."""
        # Use current time if not provided
        meal_time = meal_data.meal_time or datetime.now()
        
        # Insert meal
        meal_insert = {
            "meal_name": meal_data.meal_name,
            "meal_time": meal_time.isoformat(),
            "notes": meal_data.notes
        }
        
        meal_result = self.client.table("meals").insert(meal_insert).execute()
        
        if not meal_result.data:
            raise Exception("Failed to create meal")
        
        meal_id = meal_result.data[0]["id"]
        
        # Insert meal foods
        meal_foods_insert = [
            {
                "meal_id": meal_id,
                "food_id": mf.food_id,
                "quantity": mf.quantity
            }
            for mf in meal_data.foods
        ]
        
        self.client.table("meal_foods").insert(meal_foods_insert).execute()
        
        # Return full meal with foods
        return self.get_meal(meal_id)
    
    def get_meal(self, meal_id: str) -> Optional[Meal]:
        """Get a meal by ID with all foods."""
        # Get meal
        meal_result = self.client.table("meals").select("*").eq("id", meal_id).execute()
        
        if not meal_result.data:
            return None
        
        meal = meal_result.data[0]
        
        # Get meal foods with food details
        meal_foods_result = self.client.table("meal_foods").select(
            "quantity, food_id, foods(*)"
        ).eq("meal_id", meal_id).execute()
        
        foods = []
        for mf in meal_foods_result.data:
            food = Food(**mf["foods"])
            foods.append(MealFood(food=food, quantity=mf["quantity"]))
        
        return Meal(
            id=meal["id"],
            meal_name=meal["meal_name"],
            meal_time=meal["meal_time"],
            notes=meal["notes"],
            foods=foods,
            created_at=meal["created_at"]
        )
    
    def get_meals(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[Meal]:
        """Get meals with optional date filtering."""
        query = self.client.table("meals").select("*").order("meal_time", desc=True)
        
        if start_date:
            query = query.gte("meal_time", start_date.isoformat())
        
        if end_date:
            query = query.lte("meal_time", end_date.isoformat())
        
        if limit:
            query = query.limit(limit)
        
        meals_result = query.execute()
        
        # Get full meal details for each
        meals = []
        for meal_data in meals_result.data:
            meal = self.get_meal(meal_data["id"])
            if meal:
                meals.append(meal)
        
        return meals
    
    def update_meal(self, meal_id: str, meal_update: MealUpdate) -> Optional[Meal]:
        """Update a meal."""
        # Update meal basic info
        update_data = {}
        if meal_update.meal_name is not None:
            update_data["meal_name"] = meal_update.meal_name
        if meal_update.meal_time is not None:
            update_data["meal_time"] = meal_update.meal_time.isoformat()
        if meal_update.notes is not None:
            update_data["notes"] = meal_update.notes
        
        if update_data:
            self.client.table("meals").update(update_data).eq("id", meal_id).execute()
        
        # Update foods if provided
        if meal_update.foods is not None:
            # Delete existing meal foods
            self.client.table("meal_foods").delete().eq("meal_id", meal_id).execute()
            
            # Insert new meal foods
            meal_foods_insert = [
                {
                    "meal_id": meal_id,
                    "food_id": mf.food_id,
                    "quantity": mf.quantity
                }
                for mf in meal_update.foods
            ]
            
            self.client.table("meal_foods").insert(meal_foods_insert).execute()
        
        return self.get_meal(meal_id)
    
    def delete_meal(self, meal_id: str) -> bool:
        """Delete a meal (cascade deletes meal_foods)."""
        result = self.client.table("meals").delete().eq("id", meal_id).execute()
        return len(result.data) > 0
    
    def get_daily_summary(self, target_date: date) -> NutritionSummary:
        """Calculate nutrition summary for a specific day."""
        # Get start and end of day
        start_time = datetime.combine(target_date, datetime.min.time())
        end_time = datetime.combine(target_date, datetime.max.time())
        
        # Get all meals for the day
        meals = self.get_meals(start_date=start_time, end_date=end_time)
        
        # Calculate totals
        totals = {
            "total_calories": 0.0,
            "total_protein": 0.0,
            "total_carbs": 0.0,
            "total_fat": 0.0,
            "total_fiber": 0.0,
            "total_sugar": 0.0,
            "total_saturated_fat": 0.0,
            "meal_count": len(meals),
            "date": target_date.isoformat()
        }
        
        for meal in meals:
            for meal_food in meal.foods:
                food = meal_food.food
                qty = meal_food.quantity
                
                totals["total_calories"] += (food.calories or 0) * qty
                totals["total_protein"] += (food.protein or 0) * qty
                totals["total_carbs"] += (food.carbs or 0) * qty
                totals["total_fat"] += (food.fat or 0) * qty
                totals["total_fiber"] += (food.fiber or 0) * qty
                totals["total_sugar"] += (food.sugar or 0) * qty
                totals["total_saturated_fat"] += (food.saturated_fat or 0) * qty
        
        # Get user goals
        profile = self.get_user_profile()
        totals["goals"] = profile
        
        return NutritionSummary(**totals)
    
    # ============ TEMPLATE OPERATIONS ============
    
    def create_meal_template(self, template_data: MealTemplateCreate) -> MealTemplate:
        """Create a new meal template."""
        # Insert template
        template_insert = {
            "template_name": template_data.template_name
        }
        
        template_result = self.client.table("meal_templates").insert(template_insert).execute()
        
        if not template_result.data:
            raise Exception("Failed to create meal template")
        
        template_id = template_result.data[0]["id"]
        
        # Insert template foods
        template_foods_insert = [
            {
                "template_id": template_id,
                "food_id": mf.food_id,
                "quantity": mf.quantity
            }
            for mf in template_data.foods
        ]
        
        self.client.table("meal_template_foods").insert(template_foods_insert).execute()
        
        # Return full template with foods
        return self.get_meal_template(template_id)
    
    def get_meal_template(self, template_id: str) -> Optional[MealTemplate]:
        """Get a meal template by ID with all foods."""
        # Get template
        template_result = self.client.table("meal_templates").select("*").eq("id", template_id).execute()
        
        if not template_result.data:
            return None
        
        template = template_result.data[0]
        
        # Get template foods with food details
        template_foods_result = self.client.table("meal_template_foods").select(
            "quantity, food_id, foods(*)"
        ).eq("template_id", template_id).execute()
        
        foods = []
        for tf in template_foods_result.data:
            food = Food(**tf["foods"])
            foods.append(MealFood(food=food, quantity=tf["quantity"]))
        
        return MealTemplate(
            id=template["id"],
            template_name=template["template_name"],
            foods=foods,
            created_at=template["created_at"]
        )
    
    def list_meal_templates(self) -> List[MealTemplate]:
        """List all meal templates."""
        templates_result = self.client.table("meal_templates").select("*").order("template_name").execute()
        
        templates = []
        for template_data in templates_result.data:
            template = self.get_meal_template(template_data["id"])
            if template:
                templates.append(template)
        
        return templates
    
    def use_meal_template(self, template_use: MealTemplateUse) -> Meal:
        """Log a meal from a template."""
        # Get template
        template = self.get_meal_template(template_use.template_id)
        
        if not template:
            raise Exception(f"Template not found: {template_use.template_id}")
        
        # Create meal from template
        meal_data = MealCreate(
            meal_name=template_use.meal_name,
            meal_time=template_use.meal_time,
            notes=template_use.notes,
            foods=[
                MealFoodInput(food_id=mf.food.id, quantity=mf.quantity)
                for mf in template.foods
            ]
        )
        
        return self.create_meal(meal_data)
    
    def delete_meal_template(self, template_id: str) -> bool:
        """Delete a meal template (cascade deletes template foods)."""
        result = self.client.table("meal_templates").delete().eq("id", template_id).execute()
        return len(result.data) > 0
    
    # ============ USER PROFILE OPERATIONS ============
    
    def get_user_profile(self) -> Optional[UserProfile]:
        """Get the user profile (single user system)."""
        result = self.client.table("users").select("*").limit(1).execute()
        
        if not result.data:
            return None
        
        return UserProfile(**result.data[0])
    
    def update_user_profile(self, profile_update: UserProfileUpdate) -> UserProfile:
        """Update or create user profile."""
        # Check if profile exists
        existing = self.get_user_profile()
        
        update_data = profile_update.model_dump(exclude_none=True)
        
        if existing:
            # Update existing profile
            result = self.client.table("users").update(update_data).eq("id", existing.id).execute()
        else:
            # Create new profile
            result = self.client.table("users").insert(update_data).execute()
        
        if not result.data:
            raise Exception("Failed to update user profile")
        
        return UserProfile(**result.data[0])


# Global database instance
db = Database()

