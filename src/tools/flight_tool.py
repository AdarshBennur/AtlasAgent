"""
Flight Search Tool for AI Travel Planner Agent.
Searches flights from source to destination with filtering and sorting.
"""

import json
from datetime import datetime
from typing import Optional
from langchain_core.tools import tool

from ..data_loader import load_flights


def parse_datetime(dt_str: str) -> datetime:
    """Parse ISO format datetime string."""
    return datetime.fromisoformat(dt_str)


def calculate_duration_minutes(departure: str, arrival: str) -> int:
    """Calculate flight duration in minutes."""
    dep_time = parse_datetime(departure)
    arr_time = parse_datetime(arrival)
    duration = arr_time - dep_time
    return int(duration.total_seconds() / 60)


def format_duration(minutes: int) -> str:
    """Format duration in human-readable format."""
    hours = minutes // 60
    mins = minutes % 60
    if hours > 0:
        return f"{hours}h {mins}m"
    return f"{mins}m"


@tool
def search_flights(
    source: str, 
    destination: str, 
    sort_by: str = "price"
) -> str:
    """
    Search for flights from source city to destination city.
    
    Use this tool when you need to find available flights between two cities.
    The tool will return matching flights sorted by price (cheapest first) or 
    duration (fastest first).
    
    Args:
        source: The departure city name (e.g., "Delhi", "Mumbai", "Bangalore")
        destination: The arrival city name (e.g., "Goa", "Jaipur", "Chennai")
        sort_by: How to sort results - "price" for cheapest first, "duration" for fastest first
        
    Returns:
        JSON string containing matching flights with details including airline,
        departure/arrival times, price, and duration. Returns error message if
        no flights found.
    """
    try:
        flights = load_flights()
        
        # Normalize city names for case-insensitive matching
        source_lower = source.lower().strip()
        destination_lower = destination.lower().strip()
        
        # Filter flights by source and destination
        matching_flights = []
        for flight in flights:
            from_city = flight.get("from", "").lower().strip()
            to_city = flight.get("to", "").lower().strip()
            
            if from_city == source_lower and to_city == destination_lower:
                # Calculate duration
                duration_mins = calculate_duration_minutes(
                    flight["departure_time"],
                    flight["arrival_time"]
                )
                
                # Create enriched flight record
                enriched_flight = {
                    "flight_id": flight["flight_id"],
                    "airline": flight["airline"],
                    "from": flight["from"],
                    "to": flight["to"],
                    "departure_time": flight["departure_time"],
                    "arrival_time": flight["arrival_time"],
                    "price": flight["price"],
                    "duration_minutes": duration_mins,
                    "duration_formatted": format_duration(duration_mins)
                }
                matching_flights.append(enriched_flight)
        
        if not matching_flights:
            # Check if cities exist in dataset
            all_cities = set()
            for f in flights:
                all_cities.add(f.get("from", "").lower())
                all_cities.add(f.get("to", "").lower())
            
            if source_lower not in all_cities:
                return json.dumps({
                    "error": f"Source city '{source}' not found in flight data",
                    "available_cities": sorted([c.title() for c in all_cities])
                })
            if destination_lower not in all_cities:
                return json.dumps({
                    "error": f"Destination city '{destination}' not found in flight data",
                    "available_cities": sorted([c.title() for c in all_cities])
                })
            
            return json.dumps({
                "error": f"No direct flights found from {source} to {destination}",
                "suggestion": "Try searching for alternative routes or nearby cities"
            })
        
        # Sort flights
        if sort_by.lower() == "duration":
            matching_flights.sort(key=lambda x: x["duration_minutes"])
        else:  # Default to price
            matching_flights.sort(key=lambda x: x["price"])
        
        # Return top 5 results
        top_flights = matching_flights[:5]
        
        result = {
            "total_found": len(matching_flights),
            "showing": len(top_flights),
            "sort_by": sort_by,
            "flights": top_flights,
            "recommendation": {
                "cheapest": min(matching_flights, key=lambda x: x["price"]),
                "fastest": min(matching_flights, key=lambda x: x["duration_minutes"])
            } if len(matching_flights) > 1 else None
        }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"Error searching flights: {str(e)}"
        })
