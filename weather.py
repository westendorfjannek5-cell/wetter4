"""
Abfrage der aktuellen Wetterdaten und der Tagesvorhersage über die Open-Meteo API.
"""

import requests

from config import (
    WEATHER_API_URL,
    CURRENT_PARAMS,
    DAILY_PARAMS,
    FORECAST_DAYS,
    REQUEST_TIMEOUT,
)


class WeatherError(Exception):
    """Wird ausgelöst, wenn die Wetterdaten nicht abgerufen werden können."""


def get_weather(lat, lon):
    """
    Ruft aktuelles Wetter UND die Tagesvorhersage für die angegebenen
    Koordinaten ab.

    Gibt ein Dict zurück: {"current": {...}, "daily": {...}}
    """
    url = (
        f"{WEATHER_API_URL}"
        f"?latitude={lat}"
        f"&longitude={lon}"
        f"&current={CURRENT_PARAMS}"
        f"&daily={DAILY_PARAMS}"
        f"&forecast_days={FORECAST_DAYS}"
        f"&timezone=auto"
    )

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise WeatherError(f"Wetterdaten konnten nicht abgerufen werden: {exc}") from exc

    data = response.json()

    if "current" not in data or "daily" not in data:
        raise WeatherError("Unerwartete Antwort vom Wetterdienst.")

    return {"current": data["current"], "daily": data["daily"]}


def get_daily_forecast_list(daily):
    """
    Wandelt die spaltenweise 'daily'-Struktur von Open-Meteo in eine Liste
    von Tages-Dicts um, die sich leicht durchlaufen lässt.
    """
    days = []
    for i in range(len(daily["time"])):
        days.append({
            "date": daily["time"][i],
            "weather_code": daily["weather_code"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "feels_max": daily["apparent_temperature_max"][i],
            "feels_min": daily["apparent_temperature_min"][i],
            "precipitation_sum": daily["precipitation_sum"][i],
            "precipitation_prob": daily["precipitation_probability_max"][i],
            "wind_max": daily["wind_speed_10m_max"][i],
            "uv_index_max": daily["uv_index_max"][i],
            "sunrise": daily["sunrise"][i],
            "sunset": daily["sunset"][i],
        })
    return days
