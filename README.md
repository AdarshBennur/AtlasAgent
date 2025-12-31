# AI Travel Planner Agent

An intelligent, agentic AI system that helps users plan personalized travel itineraries using LangChain and Google Gemini.

## 🌟 Features

- **Flight Search**: Find flights between cities, sorted by price or duration
- **Hotel Recommendations**: Get hotel suggestions based on rating, price, and amenities
- **Places Discovery**: Discover tourist attractions and activities
- **Weather Forecast**: Real-time weather data for travel dates (Open-Meteo API)
- **Budget Estimation**: Comprehensive cost breakdown for your trip
- **Day-wise Itinerary**: Structured travel plans with reasoning

## 🛠️ Tech Stack

- **Python 3.10+**
- **LangChain** - Agent framework with ReAct pattern
- **Google Gemini** - LLM for reasoning and responses
- **Streamlit** - Interactive web interface
- **Open-Meteo API** - Weather forecasts (no API key required)

## 📁 Project Structure

```
AtlasAgent/
├── data/
│   ├── flights.json       # Flight data (30 flights)
│   ├── hotels.json        # Hotel data (40 hotels)
│   └── places.json        # Places data (40 attractions)
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration and constants
│   ├── data_loader.py     # JSON loading utilities
│   ├── agent.py           # LangChain ReAct agent
│   └── tools/
│       ├── __init__.py
│       ├── flight_tool.py
│       ├── hotel_tool.py
│       ├── places_tool.py
│       ├── weather_tool.py
│       └── budget_tool.py
├── app.py                 # Streamlit application
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
cd AtlasAgent
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

1. Get a Google Gemini API key from: <https://makersuite.google.com/app/apikey>
2. Copy `.env.example` to `.env`:

   ```bash
   cp .env.example .env
   ```

3. Add your API key to `.env`:

   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage

1. Enter your Google API key in the sidebar
2. Select departure and destination cities
3. Choose travel dates and duration (3-7 days)
4. Set your budget and preferences
5. Click "Plan My Trip"
6. View your personalized itinerary!

## 🏙️ Supported Cities

Delhi, Mumbai, Goa, Bangalore, Chennai, Hyderabad, Kolkata, Jaipur

## 🔧 LangChain Tools

| Tool | Description |
|------|-------------|
| `search_flights` | Search flights by source/destination, sort by price or duration |
| `recommend_hotels` | Find hotels by city, rating, price, and amenities |
| `discover_places` | Discover attractions by type (temple, beach, museum, etc.) |
| `get_weather` | Fetch weather forecast from Open-Meteo API |
| `estimate_budget` | Calculate total trip cost with breakdown |

## 🧪 Sample Query

```
Plan a 3-day trip from Delhi to Goa starting on 2025-02-10.
Maximum budget: ₹15000
Minimum hotel rating: 4 stars
Preferred activities: beach, temple
Number of travelers: 2
```

## 📊 Expected Output

The agent produces:

- ✅ Trip Summary
- ✅ Selected Flight (with price and reasoning)
- ✅ Hotel Recommendation (with rating and amenities)
- ✅ Day-wise Itinerary (activities for each day)
- ✅ Weather Forecast (temperature and conditions)
- ✅ Budget Breakdown (flights, hotel, daily expenses)

## ⚠️ Important Notes

- The agent uses **real agentic reasoning** (not hardcoded responses)
- Set `verbose=True` to see the agent's thought process
- Weather API is free and requires no key
- Flight/hotel data is from local JSON files (not live APIs)

## 📝 License

This project is for educational purposes as part of B.Tech CSE coursework.
