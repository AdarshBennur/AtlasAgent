"""
Hotel Recommendation Tool for AI Travel Planner Agent.
Recommends hotels in a city with filtering by rating and price.
"""

import json
from typing import Optional, List
from langchain_core.tools import tool

from ..data_loader import load_hotels


@tool
def recommend_hotels(
    city: str,
    min_stars: int = 3,
    max_price: Optional[int] = None,
    required_amenities: Optional[List[str]] = None
) -> str:
    """
    Recommend hotels in a destination city based on rating and budget.
    
    Use this tool to find suitable accommodation options for travelers.
    Hotels are filtered by city, minimum star rating, and optionally by
    maximum price per night and required amenities.
    
    Args:
        city: The destination city name (e.g., "Goa", "Delhi", "Mumbai")
        min_stars: Minimum star rating (1-5), defaults to 3
        max_price: Maximum price per night in INR (optional)
        required_amenities: List of required amenities like ["wifi", "pool", "gym"] (optional)
        
    Returns:
        JSON string containing matching hotels sorted by star rating (highest first),
        with details including name, price, stars, and amenities.
    """
    try:
        hotels = load_hotels()
        
        # Normalize city name
        city_lower = city.lower().strip()
        
        # Filter hotels
        matching_hotels = []
        for hotel in hotels:
            hotel_city = hotel.get("city", "").lower().strip()
            
            # City filter
            if hotel_city != city_lower:
                continue
            
            # Star rating filter
            stars = hotel.get("stars", 0)
            if stars < min_stars:
                continue
            
            # Price filter
            price = hotel.get("price_per_night", 0)
            if max_price is not None and price > max_price:
                continue
            
            # Amenities filter
            hotel_amenities = [a.lower() for a in hotel.get("amenities", [])]
            if required_amenities:
                required_lower = [a.lower() for a in required_amenities]
                if not all(amenity in hotel_amenities for amenity in required_lower):
                    continue
            
            # Add to matching list
            matching_hotels.append({
                "hotel_id": hotel["hotel_id"],
                "name": hotel["name"],
                "city": hotel["city"],
                "stars": hotel["stars"],
                "price_per_night": hotel["price_per_night"],
                "amenities": hotel["amenities"],
                "value_score": round(stars / (price / 1000), 2)  # Stars per 1000 INR
            })
        
        if not matching_hotels:
            # Check if city exists
            all_cities = set(h.get("city", "").lower() for h in hotels)
            
            if city_lower not in all_cities:
                return json.dumps({
                    "error": f"City '{city}' not found in hotel data",
                    "available_cities": sorted([c.title() for c in all_cities])
                })
            
            return json.dumps({
                "error": f"No hotels found matching criteria in {city}",
                "suggestion": "Try lowering minimum stars or increasing max price"
            })
        
        # Sort by stars (descending), then by price (ascending)
        matching_hotels.sort(key=lambda x: (-x["stars"], x["price_per_night"]))
        
        # Get recommendations
        top_hotels = matching_hotels[:5]
        
        result = {
            "city": city.title(),
            "total_found": len(matching_hotels),
            "showing": len(top_hotels),
            "filters_applied": {
                "min_stars": min_stars,
                "max_price": max_price,
                "required_amenities": required_amenities
            },
            "hotels": top_hotels,
            "recommendations": {
                "best_rated": max(matching_hotels, key=lambda x: x["stars"]),
                "best_value": max(matching_hotels, key=lambda x: x["value_score"]),
                "cheapest": min(matching_hotels, key=lambda x: x["price_per_night"])
            }
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"Error searching hotels: {str(e)}"
        })
