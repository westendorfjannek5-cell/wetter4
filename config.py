"""
Zentrale Konfiguration für die Wetter-App.
"""

import os
from dotenv import load_dotenv

# Lädt Variablen aus einer .env-Datei (falls vorhanden) ins Environment
load_dotenv()

# --- Geocoding ---
GEOCODING_USER_AGENT = "python_wetter_app"

# --- Wetter-API (Open-Meteo, kein Key nötig) ---
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

CURRENT_PARAMS = (
    "temperature_2m,apparent_temperature,relative_humidity_2m,"
    "precipitation,wind_speed_10m,wind_direction_10m,weather_code,"
    "surface_pressure"
)

DAILY_PARAMS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "apparent_temperature_max,apparent_temperature_min,"
    "precipitation_sum,precipitation_probability_max,"
    "wind_speed_10m_max,uv_index_max,sunrise,sunset"
)

FORECAST_DAYS = 7

REQUEST_TIMEOUT = 10

# --- Gemini API (für KI-generierten Wetterbericht) ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)
