from __future__ import annotations

import sys
import logging
import requests
from typing import Any, Dict, List

from mcp.server.fastmcp import FastMCP 

# Configuring API
API_BASE = "https://www.themealdb.com/api/json/v1/1/"

# Logging Setup
logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("mcp.mealdb")

# Helper Function

def fetch_meals_data(endpoint: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """Handles API calls, errors, and checks for 'meals: null' results."""
    url = API_BASE + endpoint
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status() 
        data = response.json()
        
        meals = data.get('meals')
        if meals is None:
            log.info(f"TheMealDB returned no results for endpoint: {endpoint}")
            return []
            
        return meals

    except requests.exceptions.RequestException as e:
        log.error(f"TheMealDB API call failed at {url}: {e}")
        raise ValueError(f"TheMealDB API call failed: {e}") from e
    except Exception as e:
        log.error(f"An unexpected error occurred: {e}")
        raise ValueError(f"Unexpected server error: {e}") from e


# Defining Tools

mcp = FastMCP("TheMealDB Recipes")


@mcp.tool()
def search_meals_by_name(query: str, limit: int = 5) -> List[Dict[str, str | int]]:
    """Search meals by name and return a list of small cards."""
    limit = max(1, min(limit, 25))
    meals_data = fetch_meals_data("search.php", params={"s": query})
    
    results = []
    for meal in meals_data:
        results.append({
            "id": meal.get("idMeal", ""),
            "name": meal.get("strMeal", ""),
            "area": meal.get("strArea", ""),
            "category": meal.get("strCategory", ""),
            "thumb": meal.get("strMealThumb", "")
        })
        if len(results) >= limit:
            break
            
    return results


@mcp.tool()
def meals_by_ingredient(ingredient: str, limit: int = 12) -> List[Dict[str, str]]:
    """List meals filtered by a main ingredient."""
    meals_data = fetch_meals_data("filter.php", params={"i": ingredient})

    results = []
    for meal in meals_data:
        results.append({
            "id": meal.get("idMeal", ""),
            "name": meal.get("strMeal", ""),
            "thumb": meal.get("strMealThumb", "")
        })
        if len(results) >= limit:
            break
            
    return results


@mcp.tool()
def meal_details(id: str) -> Dict[str, Any]:
    """Get full details for a meal by its ID."""
    meals_data = fetch_meals_data("lookup.php", params={"i": str(id)})

    if not meals_data:
        return {} 

    meal = meals_data[0]
    
    ingredients = []
    for i in range(1, 21):
        ingredient = meal.get(f"strIngredient{i}")
        measure = meal.get(f"strMeasure{i}")

        if ingredient and ingredient.strip():
            ingredients.append({
                "name": ingredient.strip(),
                "measure": (measure.strip() if measure else "")
            })
        else:
            break 
            
    return {
        "id": meal.get("idMeal", ""),
        "name": meal.get("strMeal", ""),
        "category": meal.get("strCategory", ""),
        "area": meal.get("strArea", ""),
        "instructions": meal.get("strInstructions", ""),
        "image": meal.get("strMealThumb", ""),
        "source": meal.get("strSource", ""),
        "youtube": meal.get("strYoutube", ""),
        "ingredients": ingredients
    }


@mcp.tool()
def random_meal() -> Dict[str, Any]:
    """Get a single random meal."""
    meals_data = fetch_meals_data("random.php")
    
    if not meals_data:
        return {}
    
    random_id = meals_data[0].get("idMeal")
    if random_id:
        return meal_details(random_id)
    
    return {}


# Main Function

if __name__ == "__main__":
    log.info("Starting TheMealDB Recipes MCP Server...")
    mcp.run(transport="stdio")