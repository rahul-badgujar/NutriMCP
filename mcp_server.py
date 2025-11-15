"""
NutriMCP - MCP Server for Personal Nutrition Tracking
FastMCP-based server providing conversational nutrition management.
"""
from datetime import datetime, date
from typing import Optional, List
from fastmcp import FastMCP
from database import db
from migrations import run_migrations_on_startup
from models import (
    FoodCreate, NutritionValue,
    MealCreate, MealUpdate, MealFoodInput,
    MealTemplateCreate, MealTemplateUse,
    UserProfileUpdate
)

# Initialize FastMCP app
mcp = FastMCP("NutriMCP")

# Run database migrations on startup
print("="*60)
print("NutriMCP Server Starting...")
print("="*60)
run_migrations_on_startup(db.client)
print()


# ============ FOOD MANAGEMENT TOOLS ============

@mcp.tool()
def create_food(
    name: str,
    serving_size: str,
    calories: Optional[float] = None,
    protein: Optional[float] = None,
    carbs: Optional[float] = None,
    fat: Optional[float] = None,
    fiber: Optional[float] = None,
    sugar: Optional[float] = None,
    saturated_fat: Optional[float] = None,
    calories_unit: str = "kcal",
    macro_unit: str = "g"
) -> dict:
    """
    Create a custom food with nutritional information.

    All nutritional values are stored in standard units:
    - Calories: kcal
    - Macros: grams (g)

    Args:
        name: Food name (e.g., "Grilled Chicken Breast")
        serving_size: Serving size description (e.g., "100g", "1 cup", "1 piece")
        calories: Calories per serving
        protein: Protein per serving
        carbs: Carbohydrates per serving
        fat: Fat per serving
        fiber: Fiber per serving
        sugar: Sugar per serving
        saturated_fat: Saturated fat per serving
        calories_unit: Unit for calories (default: "kcal")
        macro_unit: Unit for all macro values (default: "g")

    Returns:
        Created food with ID and all details
    """
    try:
        # Build food data with units
        food_data = FoodCreate(
            name=name,
            serving_size=serving_size,
            calories=NutritionValue(
                value=calories, unit=calories_unit) if calories is not None else None,
            protein=NutritionValue(
                value=protein, unit=macro_unit) if protein is not None else None,
            carbs=NutritionValue(
                value=carbs, unit=macro_unit) if carbs is not None else None,
            fat=NutritionValue(
                value=fat, unit=macro_unit) if fat is not None else None,
            fiber=NutritionValue(
                value=fiber, unit=macro_unit) if fiber is not None else None,
            sugar=NutritionValue(
                value=sugar, unit=macro_unit) if sugar is not None else None,
            saturated_fat=NutritionValue(
                value=saturated_fat, unit=macro_unit) if saturated_fat is not None else None,
        )

        food = db.create_food(food_data)
        return {
            "success": True,
            "food": food.model_dump(),
            "message": f"Food '{name}' created successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def list_foods(search: Optional[str] = None) -> dict:
    """
    List all custom foods, optionally filtered by search term.

    Args:
        search: Optional search term to filter foods by name

    Returns:
        List of foods with all nutritional information
    """
    try:
        foods = db.list_foods(search=search)
        return {
            "success": True,
            "count": len(foods),
            "foods": [food.model_dump() for food in foods]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def delete_food(food_id: str) -> dict:
    """
    Delete a custom food.

    Args:
        food_id: UUID of the food to delete

    Returns:
        Success confirmation
    """
    try:
        deleted = db.delete_food(food_id)
        if deleted:
            return {
                "success": True,
                "message": "Food deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": "Food not found"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============ MEAL MANAGEMENT TOOLS ============

@mcp.tool()
def log_meal(
    meal_name: str,
    foods: List[dict],
    meal_time: Optional[str] = None,
    notes: Optional[str] = None
) -> dict:
    """
    Log a new meal with foods and quantities.

    Args:
        meal_name: Name of the meal (e.g., "Breakfast", "Lunch", "Dinner", "Snack")
        foods: List of foods with quantities, each item should have:
               - food_id: UUID of the food
               - quantity: Number of servings (can be decimal, e.g., 1.5)
        meal_time: ISO timestamp for the meal (defaults to now)
        notes: Optional notes about the meal

    Returns:
        Created meal with all foods and calculated nutrition
    """
    try:
        # Parse meal_time if provided
        parsed_time = datetime.fromisoformat(meal_time) if meal_time else None

        # Parse foods
        meal_foods = [MealFoodInput(**food) for food in foods]

        # Create meal
        meal_data = MealCreate(
            meal_name=meal_name,
            meal_time=parsed_time,
            foods=meal_foods,
            notes=notes
        )

        meal = db.create_meal(meal_data)

        # Calculate totals
        totals = {
            "calories": sum((mf.food.calories or 0) * mf.quantity for mf in meal.foods),
            "protein": sum((mf.food.protein or 0) * mf.quantity for mf in meal.foods),
            "carbs": sum((mf.food.carbs or 0) * mf.quantity for mf in meal.foods),
            "fat": sum((mf.food.fat or 0) * mf.quantity for mf in meal.foods),
        }

        return {
            "success": True,
            "meal": meal.model_dump(),
            "nutrition_totals": totals,
            "message": f"Meal '{meal_name}' logged successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def get_meals(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: Optional[int] = None
) -> dict:
    """
    Fetch logged meals with optional date filtering.

    Args:
        start_date: ISO date/datetime to filter from (inclusive)
        end_date: ISO date/datetime to filter to (inclusive)
        limit: Maximum number of meals to return

    Returns:
        List of meals with foods and nutrition
    """
    try:
        # Parse dates if provided
        parsed_start = datetime.fromisoformat(
            start_date) if start_date else None
        parsed_end = datetime.fromisoformat(end_date) if end_date else None

        meals = db.get_meals(
            start_date=parsed_start,
            end_date=parsed_end,
            limit=limit
        )

        return {
            "success": True,
            "count": len(meals),
            "meals": [meal.model_dump() for meal in meals]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def edit_meal(
    meal_id: str,
    meal_name: Optional[str] = None,
    meal_time: Optional[str] = None,
    foods: Optional[List[dict]] = None,
    notes: Optional[str] = None
) -> dict:
    """
    Edit an existing meal. Only provided fields will be updated.

    Args:
        meal_id: UUID of the meal to edit
        meal_name: New meal name
        meal_time: New meal timestamp (ISO format)
        foods: New list of foods with quantities (replaces all foods)
        notes: New notes

    Returns:
        Updated meal with all details
    """
    try:
        # Parse meal_time if provided
        parsed_time = datetime.fromisoformat(meal_time) if meal_time else None

        # Parse foods if provided
        meal_foods = [MealFoodInput(**food)
                      for food in foods] if foods else None

        meal_update = MealUpdate(
            meal_name=meal_name,
            meal_time=parsed_time,
            foods=meal_foods,
            notes=notes
        )

        meal = db.update_meal(meal_id, meal_update)

        if not meal:
            return {
                "success": False,
                "error": "Meal not found"
            }

        return {
            "success": True,
            "meal": meal.model_dump(),
            "message": "Meal updated successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def delete_meal(meal_id: str) -> dict:
    """
    Delete a logged meal.

    Args:
        meal_id: UUID of the meal to delete

    Returns:
        Success confirmation
    """
    try:
        deleted = db.delete_meal(meal_id)
        if deleted:
            return {
                "success": True,
                "message": "Meal deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": "Meal not found"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def get_daily_summary(target_date: Optional[str] = None) -> dict:
    """
    Get nutrition summary for a specific day with goal tracking.

    Args:
        target_date: Date in ISO format (YYYY-MM-DD). Defaults to today.

    Returns:
        Daily nutrition totals, meal count, and progress towards goals
    """
    try:
        # Parse date or use today
        if target_date:
            parsed_date = date.fromisoformat(target_date)
        else:
            parsed_date = date.today()

        summary = db.get_daily_summary(parsed_date)

        result = summary.model_dump()
        result["goal_progress"] = summary.calculate_goal_progress()

        return {
            "success": True,
            "summary": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============ TEMPLATE MANAGEMENT TOOLS ============

@mcp.tool()
def create_meal_template(
    template_name: str,
    foods: List[dict]
) -> dict:
    """
    Save a meal configuration as a reusable template.

    Args:
        template_name: Name for the template (e.g., "Standard Breakfast")
        foods: List of foods with quantities, each item should have:
               - food_id: UUID of the food
               - quantity: Number of servings

    Returns:
        Created template with all foods
    """
    try:
        # Parse foods
        meal_foods = [MealFoodInput(**food) for food in foods]

        template_data = MealTemplateCreate(
            template_name=template_name,
            foods=meal_foods
        )

        template = db.create_meal_template(template_data)

        return {
            "success": True,
            "template": template.model_dump(),
            "message": f"Template '{template_name}' created successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def list_meal_templates() -> dict:
    """
    List all saved meal templates.

    Returns:
        List of all templates with their foods
    """
    try:
        templates = db.list_meal_templates()
        return {
            "success": True,
            "count": len(templates),
            "templates": [template.model_dump() for template in templates]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def use_meal_template(
    template_id: str,
    meal_name: str,
    meal_time: Optional[str] = None,
    notes: Optional[str] = None
) -> dict:
    """
    Log a meal using a saved template.

    Args:
        template_id: UUID of the template to use
        meal_name: Name for the logged meal
        meal_time: ISO timestamp for the meal (defaults to now)
        notes: Optional notes

    Returns:
        Created meal with all foods from template
    """
    try:
        # Parse meal_time if provided
        parsed_time = datetime.fromisoformat(meal_time) if meal_time else None

        template_use = MealTemplateUse(
            template_id=template_id,
            meal_name=meal_name,
            meal_time=parsed_time,
            notes=notes
        )

        meal = db.use_meal_template(template_use)

        return {
            "success": True,
            "meal": meal.model_dump(),
            "message": "Meal logged from template successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def delete_meal_template(template_id: str) -> dict:
    """
    Delete a meal template.

    Args:
        template_id: UUID of the template to delete

    Returns:
        Success confirmation
    """
    try:
        deleted = db.delete_meal_template(template_id)
        if deleted:
            return {
                "success": True,
                "message": "Template deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": "Template not found"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============ USER PROFILE TOOLS ============

@mcp.tool()
def get_user_profile() -> dict:
    """
    Get user profile with nutrition goals.

    Returns:
        User profile including daily goals for calories and macros
    """
    try:
        profile = db.get_user_profile()

        if not profile:
            return {
                "success": True,
                "profile": None,
                "message": "No profile found. Use update_user_profile to create one."
            }

        return {
            "success": True,
            "profile": profile.model_dump()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def update_user_profile(
    name: Optional[str] = None,
    daily_calorie_goal: Optional[int] = None,
    daily_protein_goal: Optional[int] = None,
    daily_carbs_goal: Optional[int] = None,
    daily_fat_goal: Optional[int] = None
) -> dict:
    """
    Update user profile and nutrition goals.

    Args:
        name: User's name
        daily_calorie_goal: Daily calorie target (kcal)
        daily_protein_goal: Daily protein target (grams)
        daily_carbs_goal: Daily carbohydrates target (grams)
        daily_fat_goal: Daily fat target (grams)

    Returns:
        Updated user profile
    """
    try:
        profile_update = UserProfileUpdate(
            name=name,
            daily_calorie_goal=daily_calorie_goal,
            daily_protein_goal=daily_protein_goal,
            daily_carbs_goal=daily_carbs_goal,
            daily_fat_goal=daily_fat_goal
        )

        profile = db.update_user_profile(profile_update)

        return {
            "success": True,
            "profile": profile.model_dump(),
            "message": "Profile updated successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import sys

    # Check for HTTP mode flag
    if len(sys.argv) > 1 and sys.argv[1] == "--http":
        # Run in HTTP mode for testing
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
        print(f"\n🌐 Starting MCP server in HTTP mode on port {port}")
        print(f"📍 Server will be available at: http://localhost:{port}")
        print(f"📚 API docs at: http://localhost:{port}/docs")
        print(f"🔄 To use STDIO mode (for MCP clients), run without --http flag\n")
        mcp.run(transport="sse", port=port)
    else:
        # Run in STDIO mode (default for MCP clients)
        print("\n📡 Starting MCP server in STDIO mode (for MCP clients)")
        print(
            "💡 For HTTP testing mode, run: uv run python mcp_server.py --http [port]\n")
        mcp.run()
