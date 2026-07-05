"""
Python Wetter-App (WetterOnline-Style)
----------------------------------------
Zeigt aktuelles Wetter + 7-Tage-Vorhersage an und lässt optional
Google Gemini einen natürlichsprachlichen Bericht mit Tipps schreiben.
"""

from location import get_coordinates, LocationError
from weather import get_weather, get_daily_forecast_list, WeatherError
from utils import print_header, format_current_weather, format_forecast_table, format_sun_times
import gemini


def run_query(city):
    """Führt eine einzelne Wetterabfrage für eine Stadt durch."""
    try:
        lat, lon, display_name = get_coordinates(city)
    except LocationError as exc:
        print(f"\n⚠️  {exc}")
        return

    try:
        result = get_weather(lat, lon)
    except WeatherError as exc:
        print(f"\n⚠️  {exc}")
        return

    current = result["current"]
    days = get_daily_forecast_list(result["daily"])
    today = days[0]

    print(format_current_weather(display_name, current))
    print(format_sun_times(today))
    print(format_forecast_table(days))

    # KI-generierter Bericht via Gemini (falls API-Key vorhanden)
    print("\n🤖 KI-Wetterbericht")
    print("-" * 60)
    if gemini.is_configured():
        try:
            report = gemini.generate_report(display_name, current, today)
            print(report)
        except gemini.GeminiError as exc:
            print(f"⚠️  {exc}")
    else:
        print(
            "Kein GEMINI_API_KEY gefunden. Trage deinen Key in die .env-Datei ein,\n"
            "um hier einen KI-generierten Bericht mit Tipps zu erhalten.\n"
            "(Kostenlosen Key holen unter: https://aistudio.google.com/apikey)"
        )


def main():
    print_header("🌤️  Python Wetter-App")

    while True:
        city = input("\nStadt eingeben (oder 'q' zum Beenden): ").strip()

        if city.lower() in ("q", "quit", "exit"):
            print("\nAuf Wiedersehen! 👋")
            break

        if not city:
            print("Bitte gib eine Stadt ein.")
            continue

        run_query(city)


if __name__ == "__main__":
    main()
