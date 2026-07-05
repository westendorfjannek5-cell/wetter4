"""
Erzeugt einen natürlichsprachlichen Wetterbericht mit Tipps über die
Google Gemini API.

Benötigt einen API-Key (kostenlos erhältlich unter
https://aistudio.google.com/apikey), der als Umgebungsvariable
GEMINI_API_KEY gesetzt sein muss (z.B. über eine .env-Datei).
"""

import time
import requests

from config import GEMINI_API_KEY, GEMINI_API_URL, REQUEST_TIMEOUT


class GeminiError(Exception):
    """Wird ausgelöst, wenn die Gemini-API nicht erreichbar ist oder fehlschlägt."""


def is_configured():
    """Prüft, ob ein Gemini-API-Key hinterlegt ist."""
    return bool(GEMINI_API_KEY)


def _build_prompt(city_name, current, today):
    return (
        "Du bist ein freundlicher deutscher Wettermoderator. "
        "Schreibe einen kurzen, natürlichen Wetterbericht (max. 4-5 Sätze) "
        "für die folgende Stadt und gib am Ende einen kurzen praktischen Tipp "
        f"(z.B. Kleidung, Regenschirm, Sonnencreme).\n\n"
        f"Ort: {city_name}\n"
        f"Aktuelle Temperatur: {current['temperature_2m']}°C "
        f"(gefühlt {current['apparent_temperature']}°C)\n"
        f"Luftfeuchtigkeit: {current['relative_humidity_2m']}%\n"
        f"Niederschlag aktuell: {current['precipitation']} mm\n"
        f"Wind: {current['wind_speed_10m']} km/h\n"
        f"Höchsttemperatur heute: {today['temp_max']}°C, "
        f"Tiefsttemperatur: {today['temp_min']}°C\n"
        f"Niederschlagswahrscheinlichkeit heute: {today['precipitation_prob']}%\n"
        f"UV-Index heute: {today['uv_index_max']}\n\n"
        "Antworte nur mit dem Bericht selbst, ohne Einleitung wie 'Hier ist...'."
    )


def _request_gemini(prompt):
    if not is_configured():
        raise GeminiError("Kein GEMINI_API_KEY konfiguriert.")

    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    max_retries = 3
    response = None

    for attempt in range(max_retries):
        try:
            response = requests.post(
                f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
                json=payload,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.exceptions.RequestException as exc:
            raise GeminiError(f"Gemini-Anfrage fehlgeschlagen: {exc}") from exc

        if response.status_code == 429:
            if attempt < max_retries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            raise GeminiError(
                "Gemini-Anfrage fehlgeschlagen: Rate-Limit (429) auch nach "
                "mehreren Versuchen erreicht. Warte kurz und versuche es "
                "erneut, oder prüfe dein Kontingent unter "
                "https://aistudio.google.com/"
            )

        try:
            response.raise_for_status()
        except requests.exceptions.RequestException as exc:
            raise GeminiError(f"Gemini-Anfrage fehlgeschlagen: {exc}") from exc

        break

    data = response.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError) as exc:
        raise GeminiError("Unerwartete Antwort von Gemini.") from exc


def generate_report(city_name, current, today):
    """
    Fragt Gemini nach einem natürlichsprachlichen Wetterbericht.

    Gibt den generierten Text als String zurück.
    Wirft GeminiError bei Problemen mit der Anfrage.
    """
    return _request_gemini(_build_prompt(city_name, current, today))


def generate_chat_reply(city_name, current, today, user_message):
    """Erstellt eine kurze, hilfreiche KI-Antwort zum Wetter."""
    prompt = (
        "Du bist ein freundlicher deutscher Wetterassistent. "
        "Antworte kurz, praktisch und hilfreich auf die Frage des Nutzers. "
        "Beziehe das aktuelle Wetter, die Temperatur und den Tagesverlauf mit ein.\n\n"
        f"Ort: {city_name}\n"
        f"Aktuelle Temperatur: {current['temperature_2m']}°C "
        f"(gefühlt {current['apparent_temperature']}°C)\n"
        f"Luftfeuchtigkeit: {current['relative_humidity_2m']}%\n"
        f"Niederschlag aktuell: {current['precipitation']} mm\n"
        f"Wind: {current['wind_speed_10m']} km/h\n"
        f"Höchsttemperatur heute: {today['temp_max']}°C, "
        f"Tiefsttemperatur: {today['temp_min']}°C\n"
        f"Niederschlagswahrscheinlichkeit heute: {today['precipitation_prob']}%\n"
        f"UV-Index heute: {today['uv_index_max']}\n\n"
        f"Frage des Nutzers: {user_message}"
    )
    return _request_gemini(prompt)
