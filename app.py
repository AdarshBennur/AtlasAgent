"""
Streamlit Application for AI Travel Planner Agent.
Provides a user-friendly interface for trip planning.
"""

import streamlit as st
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import SUPPORTED_CITIES, PLACE_TYPES
from src.agent import create_travel_agent, run_travel_agent, format_itinerary_output

# Page configuration
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stAlert {
        border-radius: 10px;
    }
    .itinerary-box {
        background-color: #f0f7ff;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1E88E5;
    }
    .agent-trace {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 5px;
        font-family: monospace;
        font-size: 0.85rem;
        max-height: 400px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">🌍 AI Travel Planner</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Plan your perfect trip with intelligent recommendations</p>', unsafe_allow_html=True)

# Sidebar for API Key and Settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Key input
    api_key = st.text_input(
        "Google API Key",
        type="password",
        help="Enter your Google Gemini API key. Get one at https://makersuite.google.com/app/apikey"
    )
    
    if not api_key:
        st.warning("Please enter your Google API key to use the planner.")
    
    st.divider()
    
    # Advanced settings
    st.subheader("Advanced Options")
    show_reasoning = st.checkbox(
        "Show Agent Reasoning",
        value=True,
        help="Display the agent's thought process and tool calls"
    )
    
    temperature = st.slider(
        "Creativity Level",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.1,
        help="Higher = more creative, Lower = more factual"
    )
    
    st.divider()
    
    # About section
    st.subheader("About")
    st.info("""
    This AI Travel Planner uses LangChain and Google Gemini to:
    - Search flights between cities
    - Recommend hotels based on your preferences
    - Discover popular attractions
    - Check weather forecasts
    - Estimate your trip budget
    """)

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📍 Trip Details")
    
    # Source and destination
    source = st.selectbox(
        "From (Departure City)",
        options=SUPPORTED_CITIES,
        index=0,
        help="Select your departure city"
    )
    
    destination = st.selectbox(
        "To (Destination City)",
        options=[c for c in SUPPORTED_CITIES if c != source],
        index=0,
        help="Select your destination city"
    )
    
    # Dates
    col_date1, col_date2 = st.columns(2)
    with col_date1:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() + timedelta(days=7),
            min_value=datetime.now(),
            help="When do you want to start your trip?"
        )
    
    with col_date2:
        duration = st.slider(
            "Trip Duration (days)",
            min_value=3,
            max_value=7,
            value=3,
            help="How many days is your trip?"
        )

with col2:
    st.subheader("💰 Preferences")
    
    # Budget
    max_budget = st.number_input(
        "Maximum Budget (₹)",
        min_value=5000,
        max_value=100000,
        value=20000,
        step=1000,
        help="Your total budget for the trip"
    )
    
    # Hotel preferences
    min_hotel_stars = st.slider(
        "Minimum Hotel Rating",
        min_value=1,
        max_value=5,
        value=3,
        help="Minimum star rating for hotels"
    )
    
    # Place preferences
    preferred_activities = st.multiselect(
        "Preferred Activities",
        options=[p.title() for p in PLACE_TYPES],
        default=["Temple", "Beach", "Museum"],
        help="What kind of places do you want to visit?"
    )
    
    # Number of travelers
    num_travelers = st.number_input(
        "Number of Travelers",
        min_value=1,
        max_value=10,
        value=1,
        help="How many people are traveling?"
    )

# Divider
st.divider()

# Generate query button
if st.button("🚀 Plan My Trip", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your Google API key in the sidebar.")
    elif source == destination:
        st.error("Source and destination cities must be different.")
    else:
        # Build the query
        activities_str = ", ".join([a.lower() for a in preferred_activities]) if preferred_activities else "sightseeing"
        
        query = f"""Plan a {duration}-day trip from {source} to {destination} starting on {start_date.strftime('%Y-%m-%d')}.

My preferences:
- Maximum total budget: ₹{max_budget}
- Minimum hotel rating: {min_hotel_stars} stars
- Preferred activities: {activities_str}
- Number of travelers: {num_travelers}

Please:
1. Find the best flight options from {source} to {destination}
2. Recommend a suitable hotel in {destination} with at least {min_hotel_stars} stars
3. Suggest {duration} days worth of places to visit based on my interests
4. Check the weather forecast for my travel dates
5. Calculate the total estimated budget

Create a detailed day-by-day itinerary and explain your recommendations."""

        # Show the query being processed
        with st.expander("📝 Your Query", expanded=False):
            st.text(query)
        
        # Run the agent
        with st.spinner("🔄 Planning your perfect trip... This may take a minute."):
            try:
                # Create agent with user's API key
                agent_executor = create_travel_agent(
                    temperature=temperature,
                    verbose=show_reasoning,
                    api_key=api_key
                )
                
                # Run the query
                result = run_travel_agent(
                    query=query,
                    agent_executor=agent_executor,
                    verbose=show_reasoning
                )
                
                # Display results
                st.success("✅ Trip planned successfully!")
                
                # Main itinerary output
                st.subheader("📋 Your Personalized Itinerary")
                formatted_output = format_itinerary_output(result)
                st.markdown(formatted_output)
                
                # Show agent reasoning if enabled
                if show_reasoning and "intermediate_steps" in result:
                    with st.expander("🧠 Agent Reasoning Process", expanded=False):
                        steps = result.get("intermediate_steps", [])
                        if steps:
                            for i, step in enumerate(steps, 1):
                                # Handle both dict and tuple formats
                                if isinstance(step, dict):
                                    tool_name = step.get("tool", "Unknown")
                                    tool_input = step.get("input", {})
                                    tool_output = step.get("output", "")
                                    
                                    st.markdown(f"**Step {i}: {tool_name}**")
                                    st.code(f"Input: {tool_input}", language="json")
                                    st.markdown("**Result:**")
                                    st.code(tool_output[:1000] + "..." if len(tool_output) > 1000 else tool_output)
                                else:
                                    # Legacy tuple format support
                                    action, observation = step
                                    st.markdown(f"**Step {i}: {action.tool}**")
                                    st.code(f"Input: {action.tool_input}", language="json")
                                    st.markdown("**Result:**")
                                    st.code(observation[:1000] + "..." if len(observation) > 1000 else observation)
                                st.divider()
                        else:
                            st.info("No intermediate steps recorded.")
                
            except Exception as e:
                st.error(f"❌ Error planning trip: {str(e)}")
                st.info("Please check your API key and try again.")

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #888; font-size: 0.9rem;">
    Built with LangChain & Google Gemini | AI Travel Planner Agent
</div>
""", unsafe_allow_html=True)
