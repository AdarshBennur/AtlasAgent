"""
Budget Estimation Tool for AI Travel Planner Agent.
Calculates total trip budget including flights, hotels, and daily expenses.
"""

import json
from typing import Optional
from langchain_core.tools import tool

from ..config import DEFAULT_DAILY_EXPENSE, DEFAULT_RETURN_FLIGHT_MULTIPLIER


@tool
def estimate_budget(
    flight_price: float,
    hotel_price_per_night: float,
    num_nights: int,
    daily_expense: float = DEFAULT_DAILY_EXPENSE,
    include_return_flight: bool = True,
    num_travelers: int = 1
) -> str:
    """
    Calculate the total estimated budget for a trip.
    
    Use this tool to provide travelers with a comprehensive budget breakdown
    after finding flight and hotel options. The tool sums up all costs and
    provides a detailed breakdown.
    
    Args:
        flight_price: One-way flight price in INR
        hotel_price_per_night: Hotel rate per night in INR
        num_nights: Number of nights staying at the hotel
        daily_expense: Daily food, local transport, and activities budget in INR 
                       (default: 800 per person per day)
        include_return_flight: Whether to include return flight cost estimate (default: True)
        num_travelers: Number of people traveling (default: 1)
        
    Returns:
        JSON string with detailed budget breakdown including:
        - Flight costs (one-way and return if applicable)
        - Accommodation costs
        - Daily expenses
        - Total per person and group total
    """
    try:
        # Validate inputs
        if flight_price < 0 or hotel_price_per_night < 0:
            return json.dumps({
                "error": "Prices cannot be negative"
            })
        
        if num_nights < 1:
            return json.dumps({
                "error": "Number of nights must be at least 1"
            })
        
        if num_travelers < 1:
            return json.dumps({
                "error": "Number of travelers must be at least 1"
            })
        
        # Calculate number of days (nights + 1 for travel day)
        num_days = num_nights + 1
        
        # Calculate costs per person
        onward_flight = flight_price
        return_flight = flight_price * DEFAULT_RETURN_FLIGHT_MULTIPLIER if include_return_flight else 0
        total_flight = onward_flight + return_flight
        
        # Hotel cost (total for the room, assumed shared by group)
        total_hotel = hotel_price_per_night * num_nights
        hotel_per_person = total_hotel / num_travelers
        
        # Daily expenses (per person)
        total_daily_expenses = daily_expense * num_days
        
        # Per person total
        per_person_total = total_flight + hotel_per_person + total_daily_expenses
        
        # Group total
        group_total = (total_flight * num_travelers) + total_hotel + (total_daily_expenses * num_travelers)
        
        # Build breakdown
        breakdown = {
            "trip_summary": {
                "duration": f"{num_nights} nights / {num_days} days",
                "travelers": num_travelers,
                "include_return_flight": include_return_flight
            },
            "per_person_breakdown": {
                "flights": {
                    "onward": f"₹{onward_flight:,.0f}",
                    "return": f"₹{return_flight:,.0f}" if include_return_flight else "Not included",
                    "subtotal": f"₹{total_flight:,.0f}"
                },
                "accommodation": {
                    "per_night": f"₹{hotel_price_per_night:,.0f}",
                    "nights": num_nights,
                    "subtotal": f"₹{hotel_per_person:,.0f}",
                    "note": f"Room cost split among {num_travelers} traveler(s)" if num_travelers > 1 else None
                },
                "daily_expenses": {
                    "per_day": f"₹{daily_expense:,.0f}",
                    "days": num_days,
                    "subtotal": f"₹{total_daily_expenses:,.0f}",
                    "includes": ["Food & beverages", "Local transport", "Entry tickets", "Miscellaneous"]
                },
                "total": f"₹{per_person_total:,.0f}"
            },
            "group_total": {
                "total_flights": f"₹{total_flight * num_travelers:,.0f}",
                "total_accommodation": f"₹{total_hotel:,.0f}",
                "total_expenses": f"₹{total_daily_expenses * num_travelers:,.0f}",
                "grand_total": f"₹{group_total:,.0f}"
            },
            "budget_tips": get_budget_tips(per_person_total, num_days)
        }
        
        # Clean up None values
        if breakdown["per_person_breakdown"]["accommodation"]["note"] is None:
            del breakdown["per_person_breakdown"]["accommodation"]["note"]
        
        return json.dumps(breakdown, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"Error calculating budget: {str(e)}"
        })


def get_budget_tips(total_budget: float, num_days: int) -> list:
    """Generate budget tips based on total spend."""
    tips = []
    
    daily_average = total_budget / num_days if num_days > 0 else 0
    
    if daily_average > 5000:
        tips.append("Consider booking hotels in advance for better rates")
        tips.append("Look for combo meal deals at restaurants")
    elif daily_average > 3000:
        tips.append("Good budget balance! Consider local street food for savings")
    else:
        tips.append("Budget-friendly trip! Use public transport to save more")
    
    tips.append("Carry some cash for places that don't accept cards")
    tips.append("Book attractions online to avoid queue and sometimes get discounts")
    
    return tips
