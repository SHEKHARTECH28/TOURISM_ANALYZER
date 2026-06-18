import requests

# Coordinates mapping for our seeded cities (Expanded)
CITY_COORDINATES = {
    "Paris": {"lat": 48.8566, "lon": 2.3522, "default_temp": 18},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503, "default_temp": 20},
    "New York": {"lat": 40.7128, "lon": -74.0060, "default_temp": 16},
    "Rome": {"lat": 41.9028, "lon": 12.4964, "default_temp": 22},
    "Cairo": {"lat": 30.0444, "lon": 31.2357, "default_temp": 30},
    "Sydney": {"lat": -33.8688, "lon": 151.2093, "default_temp": 19},
    "London": {"lat": 51.5074, "lon": -0.1278, "default_temp": 15},
    "Rio de Janeiro": {"lat": -22.9068, "lon": -43.1729, "default_temp": 26},
    "Kyoto": {"lat": 35.0116, "lon": 135.7681, "default_temp": 21},
    "Cape Town": {"lat": -33.9249, "lon": 18.4241, "default_temp": 17},
    "Barcelona": {"lat": 41.3851, "lon": 2.1734, "default_temp": 20},
    "Dubai": {"lat": 25.2048, "lon": 55.2708, "default_temp": 35},
    
    # Newly Added Cities Coordinates
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "default_temp": 28},
    "Beijing": {"lat": 39.9042, "lon": 116.4074, "default_temp": 12},
    "Toronto": {"lat": 43.6532, "lon": -79.3832, "default_temp": 9},
    "San Francisco": {"lat": 37.7749, "lon": -122.4194, "default_temp": 14},
    "Istanbul": {"lat": 41.0082, "lon": 28.9784, "default_temp": 15},
    "Agra": {"lat": 27.1767, "lon": 78.0081, "default_temp": 27},
    "Cusco": {"lat": -13.5319, "lon": -71.9675, "default_temp": 11},
    "Athens": {"lat": 37.9838, "lon": 23.7275, "default_temp": 20},
    "Reykjavik": {"lat": 64.1466, "lon": -21.9426, "default_temp": 5},
    "Bangkok": {"lat": 13.7563, "lon": 100.5018, "default_temp": 29},
    "Singapore": {"lat": 1.3521, "lon": 103.8198, "default_temp": 27}
}

WEATHER_CODES = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Depositing Rime Fog", "🌫️"),
    51: ("Light Drizzle", "🌦️"),
    53: ("Moderate Drizzle", "🌦️"),
    55: ("Dense Drizzle", "🌦️"),
    61: ("Slight Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),
    71: ("Slight Snow", "❄️"),
    73: ("Moderate Snow", "❄️"),
    75: ("Heavy Snow", "❄️"),
    80: ("Slight Rain Showers", "🌦️"),
    81: ("Moderate Rain Showers", "🌦️"),
    82: ("Violent Rain Showers", "🌧️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with Slight Hail", "⛈️"),
    99: ("Thunderstorm with Heavy Hail", "⛈️")
}

def get_live_weather(city_name):
    """
    Fetch live weather for a city using Open-Meteo API.
    Returns a dictionary of weather specs, or a simulated fallback if offline/error.
    """
    coords = CITY_COORDINATES.get(city_name)
    if not coords:
        return {"temp": 20, "wind": 10.5, "desc": "Unknown Weather", "emoji": "🌡️", "status": "Simulated"}

    lat = coords["lat"]
    lon = coords["lon"]
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"

    try:
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            data = response.json().get("current_weather", {})
            temp = data.get("temperature", coords["default_temp"])
            wind = data.get("windspeed", 12.0)
            wcode = data.get("weathercode", 0)
            
            desc, emoji = WEATHER_CODES.get(wcode, ("Mild Weather", "🌡️"))
            return {
                "temp": temp,
                "wind": wind,
                "desc": desc,
                "emoji": emoji,
                "status": "Live"
            }
    except Exception as e:
        print(f"Weather API request failed for '{city_name}': {e}. Using simulated fallback.")
        
    # Offline Fallback
    fallback_temp = coords["default_temp"]
    return {
        "temp": fallback_temp,
        "wind": 8.5,
        "desc": "Mild Weather (Offline)",
        "emoji": "🌡️",
        "status": "Offline Fallback"
    }

if __name__ == "__main__":
    # Test
    print(get_live_weather("Mumbai"))
    print(get_live_weather("Singapore"))
