# HTTP Testing Mode

NutriMCP supports HTTP mode for easy testing and development without an MCP client.

## Starting HTTP Server

### Basic (Default Port 8000)
```bash
uv run python mcp_server.py --http
```

### Custom Port
```bash
uv run python mcp_server.py --http 3000
```

The server will start with:
```
🌐 Starting MCP server in HTTP mode on port 8000
📍 Server will be available at: http://localhost:8000
📚 API docs at: http://localhost:8000/docs
```

## Testing Tools

### Using Web Browser

1. **API Documentation (Swagger UI):**
   - Open: http://localhost:8000/docs
   - Interactive API documentation
   - Test all endpoints directly in browser

2. **Health Check:**
   - Open: http://localhost:8000/health
   - Quick server status check

### Using cURL

**Create a food:**
```bash
curl -X POST http://localhost:8000/tools/create_food \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Grilled Chicken Breast",
    "serving_size": "100g",
    "calories": 165,
    "protein": 31,
    "carbs": 0,
    "fat": 3.6
  }'
```

**List foods:**
```bash
curl http://localhost:8000/tools/list_foods
```

**Log a meal:**
```bash
curl -X POST http://localhost:8000/tools/log_meal \
  -H "Content-Type: application/json" \
  -d '{
    "meal_name": "Breakfast",
    "foods": [
      {"food_id": "your-food-uuid", "quantity": 1.5}
    ],
    "notes": "Post-workout meal"
  }'
```

**Get daily summary:**
```bash
curl http://localhost:8000/tools/get_daily_summary?target_date=2024-11-15
```

**Update user profile:**
```bash
curl -X POST http://localhost:8000/tools/update_user_profile \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "daily_calorie_goal": 2000,
    "daily_protein_goal": 150,
    "daily_carbs_goal": 200,
    "daily_fat_goal": 65
  }'
```

### Using Postman

1. Import OpenAPI spec from: http://localhost:8000/openapi.json
2. Create a new collection
3. Test all endpoints with visual interface

### Using Python Requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Create a food
response = requests.post(
    f"{BASE_URL}/tools/create_food",
    json={
        "name": "Brown Rice",
        "serving_size": "100g",
        "calories": 112,
        "protein": 2.6,
        "carbs": 23.5,
        "fat": 0.9
    }
)
print(response.json())

# List all foods
response = requests.get(f"{BASE_URL}/tools/list_foods")
foods = response.json()
print(f"Found {foods['count']} foods")

# Get daily summary
response = requests.get(
    f"{BASE_URL}/tools/get_daily_summary",
    params={"target_date": "2024-11-15"}
)
summary = response.json()
print(f"Total calories: {summary['summary']['total_calories']}")
```

### Using httpie

```bash
# Install httpie
pip install httpie

# Create food
http POST localhost:8000/tools/create_food \
  name="Oatmeal" \
  serving_size="100g" \
  calories:=389 \
  protein:=16.9 \
  carbs:=66.3 \
  fat:=6.9

# List foods
http GET localhost:8000/tools/list_foods

# Log meal
http POST localhost:8000/tools/log_meal \
  meal_name="Lunch" \
  foods:='[{"food_id": "uuid-here", "quantity": 2}]'
```

## Available Endpoints

When running in HTTP mode, all MCP tools are exposed as HTTP endpoints:

### Food Management
- `POST /tools/create_food` - Create a custom food
- `GET /tools/list_foods` - List all foods
- `DELETE /tools/delete_food` - Delete a food

### Meal Management
- `POST /tools/log_meal` - Log a new meal
- `GET /tools/get_meals` - Get logged meals
- `PATCH /tools/edit_meal` - Update a meal
- `DELETE /tools/delete_meal` - Delete a meal
- `GET /tools/get_daily_summary` - Get daily nutrition summary

### Template Management
- `POST /tools/create_meal_template` - Create meal template
- `GET /tools/list_meal_templates` - List templates
- `POST /tools/use_meal_template` - Log meal from template
- `DELETE /tools/delete_meal_template` - Delete template

### User Profile
- `GET /tools/get_user_profile` - Get user profile
- `PATCH /tools/update_user_profile` - Update profile

## Response Format

All endpoints return JSON with this structure:

**Success:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully"
}
```

**Error:**
```json
{
  "success": false,
  "error": "Error message here"
}
```

## CORS Configuration

The HTTP server has CORS enabled for local development, allowing requests from:
- http://localhost:*
- http://127.0.0.1:*

## Switching Between Modes

### STDIO Mode (for MCP clients like Claude Desktop)
```bash
uv run python mcp_server.py
```

### HTTP Mode (for testing/development)
```bash
uv run python mcp_server.py --http 8000
```

## Example Test Workflow

```bash
# 1. Start server in HTTP mode
uv run python mcp_server.py --http 8000

# 2. In another terminal, test the API
# Create a user profile
curl -X POST http://localhost:8000/tools/update_user_profile \
  -H "Content-Type: application/json" \
  -d '{"name": "Test User", "daily_calorie_goal": 2000}'

# Create a food
curl -X POST http://localhost:8000/tools/create_food \
  -H "Content-Type: application/json" \
  -d '{"name": "Banana", "serving_size": "1 medium", "calories": 105}'

# List foods and get the ID
curl http://localhost:8000/tools/list_foods

# Log a meal (use the food ID from previous response)
curl -X POST http://localhost:8000/tools/log_meal \
  -H "Content-Type: application/json" \
  -d '{"meal_name": "Snack", "foods": [{"food_id": "uuid-here", "quantity": 1}]}'

# Check daily summary
curl http://localhost:8000/tools/get_daily_summary
```

## Debugging

### Enable Verbose Logging
Set environment variable:
```bash
export FASTMCP_DEBUG=1  # Unix
set FASTMCP_DEBUG=1     # Windows CMD
$env:FASTMCP_DEBUG=1    # PowerShell

uv run python mcp_server.py --http 8000
```

### View Server Logs
The server outputs logs to console showing all requests and responses.

### Check Server Status
```bash
curl http://localhost:8000/health
```

## Production Notes

⚠️ **HTTP mode is for testing/development only!**

For production MCP usage:
1. Use STDIO mode (default)
2. Configure your MCP client (Claude Desktop, etc.)
3. HTTP mode doesn't include authentication/security features

## Troubleshooting

### Port Already in Use
```bash
# Try a different port
uv run python mcp_server.py --http 8001
```

### Cannot Connect to Supabase
- Check environment variables are set
- Verify internet connection
- Check Supabase dashboard for project status

### Migrations Not Applied
- Follow manual migration steps in QUICKSTART.md
- HTTP mode won't auto-apply migrations either

## Resources

- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [MCP Protocol](https://modelcontextprotocol.io/)
- [API Testing Tools](https://www.postman.com/)

