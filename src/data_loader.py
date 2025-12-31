"""
Data loading utilities for AI Travel Planner Agent.
Handles loading and parsing of JSON datasets.
"""

import json
from pathlib import Path
from typing import List, Dict, Any

from .config import DATA_DIR


def load_json_file(filename: str) -> List[Dict[str, Any]]:
    """
    Load and parse a JSON file from the data directory.
    
    Args:
        filename: Name of the JSON file to load
        
    Returns:
        List of dictionaries containing the parsed data
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        json.JSONDecodeError: If the file is not valid JSON
    """
    file_path = DATA_DIR / filename
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        raise FileNotFoundError(f"Data file not found: {file_path}")
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON in {filename}: {e.msg}", e.doc, e.pos)


def load_flights() -> List[Dict[str, Any]]:
    """
    Load flight data from flights.json.
    
    Returns:
        List of flight dictionaries with keys:
        - flight_id: Unique flight identifier
        - airline: Airline name
        - from: Source city
        - to: Destination city
        - departure_time: ISO format datetime
        - arrival_time: ISO format datetime
        - price: Price in INR
    """
    return load_json_file("flights.json")


def load_hotels() -> List[Dict[str, Any]]:
    """
    Load hotel data from hotels.json.
    
    Returns:
        List of hotel dictionaries with keys:
        - hotel_id: Unique hotel identifier
        - name: Hotel name
        - city: City name
        - stars: Star rating (1-5)
        - price_per_night: Price in INR
        - amenities: List of available amenities
    """
    return load_json_file("hotels.json")


def load_places() -> List[Dict[str, Any]]:
    """
    Load places/attractions data from places.json.
    
    Returns:
        List of place dictionaries with keys:
        - place_id: Unique place identifier
        - name: Place name
        - city: City name
        - type: Type of attraction (temple, beach, museum, etc.)
        - rating: User rating (1.0-5.0)
    """
    return load_json_file("places.json")


def get_available_cities() -> List[str]:
    """
    Get list of unique cities available across all datasets.
    
    Returns:
        Sorted list of unique city names
    """
    cities = set()
    
    # Get cities from flights (both source and destination)
    flights = load_flights()
    for flight in flights:
        cities.add(flight.get("from", ""))
        cities.add(flight.get("to", ""))
    
    # Get cities from hotels
    hotels = load_hotels()
    for hotel in hotels:
        cities.add(hotel.get("city", ""))
    
    # Get cities from places
    places = load_places()
    for place in places:
        cities.add(place.get("city", ""))
    
    # Remove empty strings and return sorted list
    cities.discard("")
    return sorted(list(cities))


def get_available_place_types() -> List[str]:
    """
    Get list of unique place types available in the dataset.
    
    Returns:
        Sorted list of unique place types
    """
    places = load_places()
    types = set()
    
    for place in places:
        place_type = place.get("type", "")
        if place_type:
            types.add(place_type)
    
    return sorted(list(types))
