# TheMealDB MCP Server (Claude Desktop Integration)

A lightweight Model Context Protocol (MCP) server built in Python using `FastMCP` that connects Claude Desktop to [TheMealDB REST API](https://www.themealdb.com/api.php). It enables natural-language recipe discovery, ingredient filtering, and structured meal lookups via four callable tools.

## Architecture & Flow

    User Prompt (Claude Desktop)
           │
           ▼ (stdio transport)
    FastMCP Server (meals_server.py)
           ├── search_meals_by_name(query, limit)     ──► /search.php
           ├── meals_by_ingredient(ingredient, limit) ──► /filter.php
           ├── meal_details(id)                       ──► /lookup.php
           └── random_meal()                          ──► /random.php
           │
           ▼
    Structured JSON Cards & Ingredient Lists

## Key Design & Engineering Highlights
* **Bounded Result Payloads:** Enforces `limit` clamping (`1` to `25` results) and returns lightweight summary cards (`id`, `name`, `area`, `category`, `thumb`) to minimize LLM context-window overhead before fetching full recipe instructions.
* **Normalized Ingredient Parsing:** Flattens TheMealDB's sparse `strIngredient1..20` and `strMeasure1..20` fields into a clean array of `{name, measure}` objects, terminating early on empty fields.
* **Resilient Error Handling & Logging:** Implements a centralized `fetch_meals_data` wrapper with 10-second request timeouts, HTTP status validation, null-payload handling (`meals: null`), and `stderr` structured logging so `stdout` remains clean for `stdio` MCP transport.

## Local Setup & Claude Desktop Configuration

1. **Install dependencies:**

        pip install mcp requests

2. **Add to your Claude Desktop config (`claude_desktop_config.json`):**

        {
          "mcpServers": {
            "mealdb-recipes": {
              "command": "python",
              "args": ["/absolute/path/to/meals_server.py"]
            }
          }
        }

3. **Restart Claude Desktop** and ask questions like *"Find vegetarian meals with paneer or chickpeas"* or *"Give me a random dinner recipe with full ingredients."*
