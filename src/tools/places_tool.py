"""
Places Discovery Tool for AI Travel Planner Agent.
Discovers tourist attractions and points of interest in a city.
"""

import json
from typing import Optional
from langchain_core.tools import tool

from ..data_loader import load_places


@tool
def discover_places(
    city: str,
    place_type: Optional[str] = None,
    min_rating: float = 3.5
) -> str:
    """
    Discover tourist attractions and points of interest in a city.
    
    Use this tool to find popular places, attractions, and activities 
    for travelers to visit in their destination city. Results are sorted
    by rating to show the best attractions first.
    
    Args:
        city: The destination city name (e.g., "Goa", "Jaipur", "Kolkata")
        place_type: Optional type filter - one of: temple, beach, museum, park, 
                    fort, lake, market, monument
        min_rating: Minimum rating threshold (1.0-5.0), defaults to 3.5
        
    Returns:
        JSON string containing matching places sorted by rating (highest first),
        with details including name, type, and user rating.
    """
    try:
        places = load_places()
        
        # Normalize inputs
        city_lower = city.lower().strip()
        type_lower = place_type.lower().strip() if place_type else None
        
        # Filter places
        matching_places = []
        for place in places:
            place_city = place.get("city", "").lower().strip()
            
            # City filter
            if place_city != city_lower:
                continue
            
            # Rating filter
            rating = place.get("rating", 0)
            if rating < min_rating:
                continue
            
            # Type filter (if specified)
            place_category = place.get("type", "").lower().strip()
            if type_lower and place_category != type_lower:
                continue
            
            matching_places.append({
                "place_id": place["place_id"],
                "name": place["name"],
                "city": place["city"],
                "type": place["type"],
                "rating": place["rating"],
                "recommended_time": get_recommended_visit_time(place["type"])
            })
        
        if not matching_places:
            # Check if city or type exists
            all_cities = set(p.get("city", "").lower() for p in places)
            all_types = set(p.get("type", "").lower() for p in places)
            
            if city_lower not in all_cities:
                return json.dumps({
                    "error": f"City '{city}' not found in places data",
                    "available_cities": sorted([c.title() for c in all_cities])
                })
            
            if type_lower and type_lower not in all_types:
                return json.dumps({
                    "error": f"Place type '{place_type}' not found",
                    "available_types": sorted(list(all_types))
                })
            
            return json.dumps({
                "error": f"No places found matching criteria in {city}",
                "suggestion": "Try lowering minimum rating or removing type filter"
            })
        
        # Sort by rating (descending)
        matching_places.sort(key=lambda x: -x["rating"])
        
        # Group by type for summary
        type_counts = {}
        for place in matching_places:
            ptype = place["type"]
            type_counts[ptype] = type_counts.get(ptype, 0) + 1
        
        result = {
            "city": city.title(),
            "total_found": len(matching_places),
            "type_filter": place_type,
            "min_rating": min_rating,
            "places": matching_places,
            "types_available": type_counts,
            "top_rated": matching_places[0] if matching_places else None
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"Error searching places: {str(e)}"
        })


def get_recommended_visit_time(place_type: str) -> str:
    """
    Get recommended visit duration based on place type.
    
    Args:
        place_type: Type of the place
        
    Returns:
        Recommended visit duration string
    """
    time_map = {
        "temple": "1-2 hours",
        "beach": "2-4 hours",
        "museum": "2-3 hours",
        "park": "1-2 hours",
        "fort": "2-3 hours",
        "lake": "1-2 hours",
        "market": "2-3 hours",
        "monument": "1-2 hours"
    }
    return time_map.get(place_type.lower(), "1-2 hours")
