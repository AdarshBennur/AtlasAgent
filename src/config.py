"""
Configuration module for AI Travel Planner Agent.
Contains constants, city coordinates, and environment setup.
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

# API Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Supported cities with their coordinates (latitude, longitude)
# Required for Open-Meteo weather API
CITY_COORDINATES = {
    "delhi": (28.6139, 77.2090),
    "mumbai": (19.0760, 72.8777),
    "goa": (15.2993, 74.1240),
    "bangalore": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "hyderabad": (17.3850, 78.4867),
    "kolkata": (22.5726, 88.3639),
    "jaipur": (26.9124, 75.7873),
}

# List of supported cities for UI dropdowns
SUPPORTED_CITIES = [
    "Delhi",
    "Mumbai", 
    "Goa",
    "Bangalore",
    "Chennai",
    "Hyderabad",
    "Kolkata",
    "Jaipur"
]

# Place types available in the dataset
PLACE_TYPES = [
    "temple",
    "beach",
    "museum",
    "park",
    "fort",
    "lake",
    "market",
    "monument"
]

# Budget estimation constants
DEFAULT_DAILY_EXPENSE = 800  # Food, local transport, activities per day (INR)
DEFAULT_RETURN_FLIGHT_MULTIPLIER = 1.8  # Estimate return flight as 80% of onward price

# Weather code mappings (WMO codes to descriptions)
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail"
}


def validate_config() -> bool:
    """
    Validate that required configuration is present.
    
    Returns:
        bool: True if configuration is valid, False otherwise
    """
    if not GOOGLE_API_KEY:
        print("Warning: GOOGLE_API_KEY not set. Please set it in .env file.")
        return False
    return True
