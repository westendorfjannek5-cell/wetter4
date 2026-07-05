"""
Hilfsfunktionen für Formatierung und Ausgabe.
"""

from icons import weather_text, weather_icon, weekday_name


def print_header(title, width=60):
    print("=" * width)
    print(title.center(width))
    print("=" * width)


def format_current_weather(city_name, current):
    code = current["weather_code"]
    icon = weather_icon(code)
    text = weather_text(code)

    lines = [
        f"\n📍 {city_name}",
        "-" * 60,
        f"{icon}  {text}",
        f"Temperatur      : {current['temperature_2m']} °C "
        f"(gefühlt {current['apparent_temperature']} °C)",
        f"Luftfeuchte     : {current['relative_humidity_2m']} %",
        f"Niederschlag    : {current['precipitation']} mm",
        f"Wind            : {current['wind_speed_10m']} km/h "
        f"({current['wind_direction_10m']}°)",
        f"Luftdruck       : {current['surface_pressure']} hPa",
    ]
    return "\n".join(lines)


def format_forecast_table(days):
    """Formatiert die 7-Tage-Vorhersage als übersichtliche Tabelle."""
    lines = ["\n📅 7-Tage-Vorhersage", "-" * 60]

    header = f"{'Tag':<12}{'Wetter':<20}{'Min/Max':<14}{'Regen':<10}{'UV':<5}"
    lines.append(header)
    lines.append("-" * 60)

    for day in days:
        weekday = weekday_name(day["date"])
        icon = weather_icon(day["weather_code"])
        text = weather_text(day["weather_code"])
        temp_range = f"{day['temp_min']:.0f}° / {day['temp_max']:.0f}°"
        rain = f"{day['precipitation_prob']:.0f}%"
        uv = f"{day['uv_index_max']:.0f}"

        row = f"{weekday:<12}{icon} {text:<17}{temp_range:<14}{rain:<10}{uv:<5}"
        lines.append(row)

    return "\n".join(lines)


def format_sun_times(today):
    sunrise = today["sunrise"].split("T")[1]
    sunset = today["sunset"].split("T")[1]
    return f"\n🌅 Sonnenaufgang: {sunrise}   🌇 Sonnenuntergang: {sunset}"
