"""
LangChain Agent for AI Travel Planner.
Implements an agent with tool-calling capabilities using Google Gemini.
"""

import os
import json
from typing import Optional
from dotenv import load_dotenv

from google import genai
from google.genai import types

from .tools import (
    search_flights,
    recommend_hotels,
    discover_places,
    get_weather,
    estimate_budget
)
from .config import GOOGLE_API_KEY, SUPPORTED_CITIES, PLACE_TYPES

# Load environment variables
load_dotenv()


# System prompt for the travel agent
SYSTEM_PROMPT = """You are an expert AI Travel Planner Agent. Your job is to help users plan 
the perfect trip by using the available tools to gather information and create personalized itineraries.

**IMPORTANT INSTRUCTIONS:**
1. ALWAYS use the tools provided to get real data - never make up flight prices, hotel names, or weather forecasts
2. Follow this workflow for trip planning:
   - First, use search_flights to find flights from source to destination
   - Then, use recommend_hotels to find suitable hotels at the destination
   - Use discover_places to find popular attractions to visit
   - Use get_weather to check weather forecast for the travel dates
   - Finally, use estimate_budget to calculate the total budget
3. After gathering all information, create a structured day-wise itinerary
4. Explain your reasoning for each recommendation (why this flight? why this hotel?)

**Supported Cities:** {cities}
**Place Types:** {place_types}

When you have gathered all information, provide a comprehensive travel plan with:
- Trip Summary
- Flight Details (selected flight with price)
- Hotel Recommendation (with rating and amenities)  
- Day-wise Itinerary (activities for each day)
- Weather Forecast (temperature and conditions)
- Budget Breakdown (flights, hotel, daily expenses, total)
"""

# Tool definitions for Gemini
TOOL_DEFINITIONS = [
    {
        "name": "search_flights",
        "description": "Search for flights from source city to destination city. Returns available flights with prices and times.",
        "parameters": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "The departure city name (e.g., 'Delhi', 'Mumbai')"
                },
                "destination": {
                    "type": "string",
                    "description": "The arrival city name (e.g., 'Goa', 'Jaipur')"
                },
                "sort_by": {
                    "type": "string",
                    "description": "How to sort results - 'price' for cheapest, 'duration' for fastest",
                    "enum": ["price", "duration"]
                }
            },
            "required": ["source", "destination"]
        }
    },
    {
        "name": "recommend_hotels",
        "description": "Recommend hotels in a destination city based on rating and budget.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The destination city name"
                },
                "min_stars": {
                    "type": "integer",
                    "description": "Minimum star rating (1-5)"
                },
                "max_price": {
                    "type": "integer",
                    "description": "Maximum price per night in INR"
                }
            },
            "required": ["city"]
        }
    },
    {
        "name": "discover_places",
        "description": "Discover tourist attractions and points of interest in a city.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The destination city name"
                },
                "place_type": {
                    "type": "string",
                    "description": "Optional type filter: temple, beach, museum, park, fort, lake, market, monument"
                },
                "min_rating": {
                    "type": "number",
                    "description": "Minimum rating threshold (1.0-5.0)"
                }
            },
            "required": ["city"]
        }
    },
    {
        "name": "get_weather",
        "description": "Get weather forecast for a destination city on specific travel dates.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The destination city name"
                },
                "start_date": {
                    "type": "string",
                    "description": "Travel start date in YYYY-MM-DD format"
                },
                "num_days": {
                    "type": "integer",
                    "description": "Number of days to get forecast for (1-7)"
                }
            },
            "required": ["city", "start_date", "num_days"]
        }
    },
    {
        "name": "estimate_budget",
        "description": "Calculate the total estimated budget for a trip.",
        "parameters": {
            "type": "object",
            "properties": {
                "flight_price": {
                    "type": "number",
                    "description": "One-way flight price in INR"
                },
                "hotel_price_per_night": {
                    "type": "number",
                    "description": "Hotel rate per night in INR"
                },
                "num_nights": {
                    "type": "integer",
                    "description": "Number of nights staying at the hotel"
                },
                "daily_expense": {
                    "type": "number",
                    "description": "Daily food, transport, activities budget in INR (default 800)"
                },
                "num_travelers": {
                    "type": "integer",
                    "description": "Number of people traveling (default 1)"
                }
            },
            "required": ["flight_price", "hotel_price_per_night", "num_nights"]
        }
    }
]


# Map tool names to functions
TOOLS_MAP = {
    "search_flights": search_flights,
    "recommend_hotels": recommend_hotels,
    "discover_places": discover_places,
    "get_weather": get_weather,
    "estimate_budget": estimate_budget
}


def create_travel_agent(
    temperature: float = 0.3,
    verbose: bool = True,
    api_key: Optional[str] = None
):
    """
    Create and configure the Travel Planner Agent.
    
    Args:
        temperature: LLM temperature (0.0-1.0), lower = more deterministic
        verbose: Whether to print agent's reasoning steps
        api_key: Optional Google API key (uses env variable if not provided)
        
    Returns:
        dict: Agent configuration
        
    Raises:
        ValueError: If API key is not provided
    """
    key = api_key or GOOGLE_API_KEY or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise ValueError(
            "Google API key not found. Please set GOOGLE_API_KEY environment variable "
            "or pass api_key parameter."
        )
    
    # Initialize Gemini client
    client = genai.Client(api_key=key)
    
    return {
        "client": client,
        "model": "gemini-flash-latest",
        "temperature": temperature,
        "verbose": verbose,
        "system_prompt": SYSTEM_PROMPT.format(
            cities=", ".join(SUPPORTED_CITIES),
            place_types=", ".join(PLACE_TYPES)
        )
    }


def run_travel_agent(
    query: str,
    agent_executor = None,
    verbose: bool = True
) -> dict:
    """
    Run a travel planning query through the agent.
    
    Args:
        query: User's travel planning request
        agent_executor: Optional pre-created agent
        verbose: Whether to print reasoning steps
        
    Returns:
        dict with 'output' and 'intermediate_steps'
    """
    if agent_executor is None:
        agent_executor = create_travel_agent(verbose=verbose)
    
    try:
        client = agent_executor["client"]
        model = agent_executor["model"]
        system_prompt = agent_executor["system_prompt"]
        temperature = agent_executor["temperature"]
        
        # Create tools config
        tools = types.Tool(function_declarations=[
            types.FunctionDeclaration(
                name=t["name"],
                description=t["description"],
                parameters=t["parameters"]
            ) for t in TOOL_DEFINITIONS
        ])
        
        # Initial message
        contents = [
            types.Content(role="user", parts=[types.Part(text=query)])
        ]
        
        intermediate_steps = []
        max_iterations = 10
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Generate response with retry for rate limits
            max_retries = 5
            for retry in range(max_retries):
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=temperature,
                            tools=[tools]
                        )
                    )
                    break  # Success, exit retry loop
                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        # Exponential backoff: 5s, 10s, 20s, 40s, 80s
                        wait_time = 5 * (2 ** retry)
                        if verbose:
                            print(f"\n⏳ Rate limit hit. Waiting {wait_time}s before retry {retry + 1}/{max_retries}...")
                        import time
                        time.sleep(wait_time)
                        if retry == max_retries - 1:
                            return {
                                "output": f"API Quota Exceeded. Please try again in a minute.",
                                "intermediate_steps": intermediate_steps,
                                "error": "rate_limit_exceeded"
                            }
                    else:
                        raise  # Non-rate-limit error
            
            # Check for function calls
            if response.candidates and response.candidates[0].content.parts:
                parts = response.candidates[0].content.parts
                has_function_call = any(hasattr(p, 'function_call') and p.function_call for p in parts)
                
                if has_function_call:
                    # Process function calls
                    contents.append(response.candidates[0].content)
                    function_responses = []
                    
                    for part in parts:
                        if hasattr(part, 'function_call') and part.function_call:
                            fc = part.function_call
                            tool_name = fc.name
                            tool_args = dict(fc.args) if fc.args else {}
                            
                            if verbose:
                                print(f"\n🔧 Tool: {tool_name}")
                                print(f"   Args: {tool_args}")
                            
                            # Execute tool
                            if tool_name in TOOLS_MAP:
                                try:
                                    result = TOOLS_MAP[tool_name].invoke(tool_args)
                                    if verbose:
                                        preview = result[:150] + "..." if len(result) > 150 else result
                                        print(f"   Result: {preview}")
                                except Exception as e:
                                    result = json.dumps({"error": str(e)})
                                    if verbose:
                                        print(f"   Error: {e}")
                                
                                intermediate_steps.append({
                                    "tool": tool_name,
                                    "input": tool_args,
                                    "output": result
                                })
                                
                                function_responses.append(
                                    types.Part(function_response=types.FunctionResponse(
                                        name=tool_name,
                                        response={"result": result}
                                    ))
                                )
                    
                    # Add function responses to conversation
                    contents.append(types.Content(role="user", parts=function_responses))
                else:
                    # No function calls - get text response
                    text_parts = [p.text for p in parts if hasattr(p, 'text') and p.text]
                    final_output = "\n".join(text_parts) if text_parts else "No response generated."
                    
                    return {
                        "output": final_output,
                        "intermediate_steps": intermediate_steps
                    }
            else:
                return {
                    "output": "No response from model.",
                    "intermediate_steps": intermediate_steps
                }
        
        return {
            "output": "Maximum iterations reached.",
            "intermediate_steps": intermediate_steps
        }
        
    except Exception as e:
        import traceback
        return {
            "output": f"Error during trip planning: {str(e)}",
            "intermediate_steps": [],
            "error": str(e),
            "traceback": traceback.format_exc()
        }


def format_itinerary_output(result: dict) -> str:
    """Format the agent's output into a clean, readable itinerary."""
    output = result.get("output", "No itinerary generated.")
    
    if not output.startswith("##") and not output.startswith("# "):
        output = "## Your Travel Itinerary\n\n" + output
    
    return output
