-- NutriMCP Database Schema for Supabase
-- 
-- NOTE: This file is provided for manual setup only.
-- The recommended approach is to use automatic migrations.
-- See migrations/ directory and migrations/README.md for details.
--
-- To use this file:
-- Run this SQL in your Supabase SQL Editor to set up the database manually

-- Users table (single user profile)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT,
    daily_calorie_goal INTEGER,
    daily_protein_goal INTEGER,
    daily_carbs_goal INTEGER,
    daily_fat_goal INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Foods table (custom food database)
-- All nutritional values stored in standard units:
-- - Calories: kcal
-- - Macros: grams (g)
CREATE TABLE foods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT UNIQUE NOT NULL,
    serving_size TEXT NOT NULL,
    calories DECIMAL,
    protein DECIMAL,
    carbs DECIMAL,
    fat DECIMAL,
    fiber DECIMAL,
    sugar DECIMAL,
    saturated_fat DECIMAL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meals table (logged meals)
CREATE TABLE meals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meal_name TEXT NOT NULL,
    meal_time TIMESTAMP WITH TIME ZONE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meal foods junction table
-- Links meals to foods with quantity (number of servings)
CREATE TABLE meal_foods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meal_id UUID NOT NULL REFERENCES meals(id) ON DELETE CASCADE,
    food_id UUID NOT NULL REFERENCES foods(id),
    quantity DECIMAL NOT NULL CHECK (quantity > 0)
);

-- Meal templates table
CREATE TABLE meal_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_name TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Meal template foods junction table
-- Links templates to foods with quantity
CREATE TABLE meal_template_foods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id UUID NOT NULL REFERENCES meal_templates(id) ON DELETE CASCADE,
    food_id UUID NOT NULL REFERENCES foods(id),
    quantity DECIMAL NOT NULL CHECK (quantity > 0)
);

-- Create indexes for better query performance
CREATE INDEX idx_meals_meal_time ON meals(meal_time);
CREATE INDEX idx_meal_foods_meal_id ON meal_foods(meal_id);
CREATE INDEX idx_meal_foods_food_id ON meal_foods(food_id);
CREATE INDEX idx_meal_template_foods_template_id ON meal_template_foods(template_id);
CREATE INDEX idx_foods_name ON foods(name);

-- Comments for documentation
COMMENT ON TABLE users IS 'Single user profile with daily nutrition goals';
COMMENT ON TABLE foods IS 'Custom food database with nutritional information';
COMMENT ON TABLE meals IS 'Logged meals with timestamp';
COMMENT ON TABLE meal_foods IS 'Junction table linking meals to foods with quantities';
COMMENT ON TABLE meal_templates IS 'Reusable meal templates';
COMMENT ON TABLE meal_template_foods IS 'Junction table linking templates to foods with quantities';

