from typing import List, Dict, Any
from app.services import (
    count_crimes_service, 
    list_crimes_service, 
    get_demographic_stats_service, 
    get_time_stats_service
)

# Tool Definitions (Schema for LLM)
TOOLS_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "count_crimes",
            "description": "Count the number of crimes matching specific criteria (borough, crime type, date range).",
            "parameters": {
                "type": "object",
                "properties": {
                    "borough": {
                        "type": "string",
                        "description": "The name of the borough (e.g., BRONX, BROOKLYN, MANHATTAN, QUEENS, STATEN ISLAND)."
                    },
                    "crime_type": {
                        "type": "string",
                        "description": "The type of offense (e.g., ROBBERY, ASSAULT, BURGLARY)."
                    },
                    "days_ago": {
                        "type": "integer",
                        "description": "Number of days ago to start counting from."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_recent_crimes",
            "description": "Get details of the most recent crimes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Number of crimes to retrieve (default 5)."
                    },
                    "borough": {
                        "type": "string",
                        "description": "Filter by borough."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_demographic_stats",
            "description": "Get demographic statistics for victims or suspects (race, sex, age).",
            "parameters": {
                "type": "object",
                "properties": {
                    "target": {
                        "type": "string",
                        "enum": ["victim", "suspect"],
                        "description": "Who to analyze: 'victim' or 'suspect'."
                    },
                    "dimension": {
                        "type": "string",
                        "enum": ["race", "sex", "age"],
                        "description": "Dimension to aggregate by: 'race', 'sex', or 'age'."
                    },
                    "borough": {
                        "type": "string",
                        "description": "Optional filter by borough."
                    }
                },
                "required": ["target", "dimension"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_time_stats",
            "description": "Analyze crime trends by time of day (hourly distribution).",
            "parameters": {
                "type": "object",
                "properties": {
                    "borough": {
                        "type": "string",
                        "description": "Optional filter by borough."
                    },
                    "crime_type": {
                        "type": "string",
                        "description": "Optional filter by crime type."
                    }
                }
            }
        }
    }
]

# --- Tool Implementations (Wrappers around Service Layer) ---

async def count_crimes(borough: str = None, crime_type: str = None, days_ago: int = None) -> Dict[str, Any]:
    count = await count_crimes_service(borough, crime_type, days_ago)
    return {"count": count, "filters": {"borough": borough, "crime_type": crime_type, "days_ago": days_ago}}

async def get_recent_crimes(limit: int = 5, borough: str = None) -> List[Dict[str, Any]]:
    # Reuse the list_crimes_service which already sorts by date desc
    crimes = await list_crimes_service(limit=limit, borough=borough)
    
    # Simplify output for LLM
    results = []
    for c in crimes:
        results.append({
            "date": c.get("date_time"),
            "type": c.get("offense_desc"),
            "borough": c.get("borough"),
            "location": c.get("premises_desc")
        })
    return results

async def get_demographic_stats(target: str, dimension: str, borough: str = None) -> Dict[str, Any]:
    results = await get_demographic_stats_service(target, dimension, borough)
    return {f"{target}_{dimension}_stats": results}

async def get_time_stats(borough: str = None, crime_type: str = None) -> Dict[str, Any]:
    results = await get_time_stats_service(borough, crime_type)
    return {"hourly_distribution": results}

# Map function names to callables
AVAILABLE_TOOLS = {
    "count_crimes": count_crimes,
    "get_recent_crimes": get_recent_crimes,
    "get_demographic_stats": get_demographic_stats,
    "get_time_stats": get_time_stats
}
