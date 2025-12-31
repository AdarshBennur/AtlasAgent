"""
Weather Lookup Tool for AI Travel Planner Agent.
Fetches real-time weather forecast using Open-Meteo API.
"""

import json
import requests
from datetime import datetime, timedelta
from typing import Optional
from langchain_core.tools import tool

from ..config import CITY_COORDINATES, WEATHER_CODES


def get_weather_description(code: int) -> str:
    """Convert WMO weather code to human-readable description."""
    return WEATHER_CODES.get(code, "Unknown conditions")


@tool
def get_weather(
    city: str,
    start_date: str,
    num_days: int = 3
) -> str:
    """
    Get weather forecast for a destination city on specific travel dates.
    
    Use this tool to check the weather conditions for the planned travel
    dates. This helps travelers pack appropriately and plan outdoor activities.
    Uses real-time data from Open-Meteo API (no API key required).
    
    Args:
        city: The destination city name (e.g., "Goa", "Delhi", "Mumbai")
        start_date: Travel start date in YYYY-MM-DD format (e.g., "2025-02-10")
        num_days: Number of days to get forecast for (1-7), defaults to 3
        
    Returns:
        JSON string containing daily weather forecast with temperature,
        conditions, and travel recommendations for each day.
    """
    try:
        # Normalize city name
        city_lower = city.lower().strip()
        
        # Get coordinates for city
        if city_lower not in CITY_COORDINATES:
            return json.dumps({
                "error": f"City '{city}' not found in coordinate database",
                "available_cities": sorted([c.title() for c in CITY_COORDINATES.keys()])
            })
        
        lat, lon = CITY_COORDINATES[city_lower]
        
        # Validate date format
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
        except ValueError:
            return json.dumps({
                "error": f"Invalid date format: {start_date}. Use YYYY-MM-DD format.",
                "example": "2025-02-10"
            })
        
        # Limit days to 7 (API limitation for free tier)
        num_days = min(max(1, num_days), 7)
        end_date = (start + timedelta(days=num_days - 1)).strftime("%Y-%m-%d")
        
        # Build Open-Meteo API URL
        api_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&daily=temperature_2m_max,temperature_2m_min,weather_code,"
            f"precipitation_probability_max,wind_speed_10m_max"
            f"&timezone=auto"
            f"&start_date={start_date}&end_date={end_date}"
        )
        
        # Make API request
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Parse daily forecasts
        daily_data = data.get("daily", {})
        dates = daily_data.get("time", [])
        max_temps = daily_data.get("temperature_2m_max", [])
        min_temps = daily_data.get("temperature_2m_min", [])
        weather_codes = daily_data.get("weather_code", [])
        rain_probs = daily_data.get("precipitation_probability_max", [])
        wind_speeds = daily_data.get("wind_speed_10m_max", [])
        
        forecasts = []
        for i in range(len(dates)):
            weather_code = weather_codes[i] if i < len(weather_codes) else 0
            rain_prob = rain_probs[i] if i < len(rain_probs) else 0
            
            forecast = {
                "date": dates[i],
                "day": get_day_name(dates[i]),
                "temperature": {
                    "max": f"{max_temps[i]}°C" if i < len(max_temps) else "N/A",
                    "min": f"{min_temps[i]}°C" if i < len(min_temps) else "N/A"
                },
                "conditions": get_weather_description(weather_code),
                "rain_probability": f"{rain_prob}%" if rain_prob else "0%",
                "wind_speed": f"{wind_speeds[i]} km/h" if i < len(wind_speeds) else "N/A",
                "recommendation": get_weather_recommendation(weather_code, rain_prob)
            }
            forecasts.append(forecast)
        
        result = {
            "city": city.title(),
            "forecast_period": f"{start_date} to {end_date}",
            "num_days": len(forecasts),
            "daily_forecast": forecasts,
            "packing_suggestions": get_packing_suggestions(forecasts),
            "data_source": "Open-Meteo API"
        }
        
        return json.dumps(result, indent=2)
        
    except requests.RequestException as e:
        return json.dumps({
            "error": f"Weather API request failed: {str(e)}",
            "suggestion": "Please try again later or check your internet connection"
        })
    except Exception as e:
        return json.dumps({
            "error": f"Error fetching weather: {str(e)}"
        })


def get_day_name(date_str: str) -> str:
    """Get day name from date string."""
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        return date.strftime("%A")
    except:
        return "Unknown"


def get_weather_recommendation(weather_code: int, rain_prob: int) -> str:
    """Get activity recommendation based on weather."""
    if weather_code in [0, 1]:  # Clear/mainly clear
        return "Perfect for outdoor sightseeing and beaches"
    elif weather_code in [2, 3]:  # Cloudy
        return "Good for temple visits and city exploration"
    elif weather_code in [45, 48]:  # Fog
        return "Best for indoor activities, museums"
    elif weather_code in [51, 53, 55, 61, 63]:  # Light-moderate rain
        return "Carry umbrella; plan for indoor backup activities"
    elif weather_code in [65, 80, 81, 82]:  # Heavy rain
        return "Plan indoor activities; avoid beaches"
    elif weather_code in [95, 96, 99]:  # Thunderstorm
        return "Stay indoors; postpone outdoor plans"
    elif rain_prob and rain_prob > 50:
        return "High chance of rain; carry rain gear"
    else:
        return "Generally favorable for travel activities"


def get_packing_suggestions(forecasts: list) -> list:
    """Generate packing suggestions based on weather forecast."""
    suggestions = ["Comfortable walking shoes"]
    
    temps = []
    rain_expected = False
    
    for f in forecasts:
        # Parse temperatures
        try:
            max_temp = float(f["temperature"]["max"].replace("°C", ""))
            temps.append(max_temp)
        except:
            pass
        
        # Check for rain
        try:
            rain_prob = int(f["rain_probability"].replace("%", ""))
            if rain_prob > 30:
                rain_expected = True
        except:
            pass
    
    if temps:
        avg_temp = sum(temps) / len(temps)
        if avg_temp > 30:
            suggestions.extend(["Light cotton clothes", "Sunscreen", "Sunglasses", "Hat/cap"])
        elif avg_temp > 20:
            suggestions.extend(["Light layers", "Sunscreen"])
        else:
            suggestions.extend(["Warm jacket", "Sweater"])
    
    if rain_expected:
        suggestions.append("Umbrella/raincoat")
    
    return suggestions
