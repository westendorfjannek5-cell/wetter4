"""
Zuordnung von Open-Meteo Wettercodes zu Beschreibungen und Emoji-Icons.
Siehe: https://open-meteo.com/en/docs (WMO Weather interpretation codes)
"""

WEATHER_CODES = {
    0: ("Sonnig", "☀️"),
    1: ("Überwiegend sonnig", "🌤️"),
    2: ("Leicht bewölkt", "⛅"),
    3: ("Bewölkt", "☁️"),
    45: ("Nebel", "🌫️"),
    48: ("Raureif", "🌫️"),
    51: ("Leichter Nieselregen", "🌦️"),
    53: ("Nieselregen", "🌦️"),
    55: ("Starker Nieselregen", "🌧️"),
    56: ("Leichter gefrierender Nieselregen", "🌧️"),
    57: ("Starker gefrierender Nieselregen", "🌧️"),
    61: ("Leichter Regen", "🌧️"),
    63: ("Regen", "🌧️"),
    65: ("Starker Regen", "🌧️"),
    66: ("Leichter gefrierender Regen", "🌧️"),
    67: ("Starker gefrierender Regen", "🌧️"),
    71: ("Leichter Schneefall", "🌨️"),
    73: ("Schneefall", "❄️"),
    75: ("Starker Schneefall", "❄️"),
    77: ("Schneekörner", "❄️"),
    80: ("Regenschauer", "🌦️"),
    81: ("Starke Regenschauer", "🌧️"),
    82: ("Heftige Regenschauer", "⛈️"),
    85: ("Leichte Schneeschauer", "🌨️"),
    86: ("Starke Schneeschauer", "🌨️"),
    95: ("Gewitter", "⛈️"),
    96: ("Gewitter mit leichtem Hagel", "⛈️"),
    99: ("Gewitter mit starkem Hagel", "⛈️"),
}

DEFAULT_TEXT = "Unbekannt"
DEFAULT_ICON = "❓"

WEEKDAYS_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def weather_text(code):
    """Gibt die deutsche Beschreibung für einen Wettercode zurück."""
    return WEATHER_CODES.get(code, (DEFAULT_TEXT, DEFAULT_ICON))[0]


def weather_icon(code):
    """Gibt das passende Emoji-Icon für einen Wettercode zurück."""
    return WEATHER_CODES.get(code, (DEFAULT_TEXT, DEFAULT_ICON))[1]


def weekday_name(date_str):
    """Wandelt ein Datum (YYYY-MM-DD) in den deutschen Wochentagsnamen um."""
    from datetime import date
    y, m, d = map(int, date_str.split("-"))
    return WEEKDAYS_DE[date(y, m, d).weekday()]
