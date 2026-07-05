# 🌤️ Python Wetter-App

Eine Wetter-App im Stil von WetterOnline: aktuelles Wetter, 7-Tage-Vorhersage
und ein KI-generierter Wetterbericht mit Tipps (via Google Gemini).

## Installation

1. Terminal/PowerShell in diesem Ordner öffnen.
2. Pakete installieren:
   ```
   py setup.py
   ```
   (installiert `requests`, `geopy`, `python-dotenv`)

## Gemini-API-Key einrichten (optional, aber empfohlen)

1. Kostenlosen API-Key holen: https://aistudio.google.com/apikey
2. Die Datei `.env.example` in `.env` umbenennen.
3. Deinen Key eintragen:
   ```
   GEMINI_API_KEY=dein_key_hier
   ```

Ohne Key funktioniert die App trotzdem — nur der KI-Bericht am Ende fällt weg.

## Starten

Am einfachsten unter Windows:

```
start.bat
```

Das öffnet eine moderne Fenster-App mit Wetteransicht, 7-Tage-Vorschau und KI-Chat.

Alternativ direkt:

```
py main.py
```

Die klassische Konsolen-Version startet dann weiter.

## Dateien

| Datei          | Zweck                                              |
|----------------|-----------------------------------------------------|
| `main.py`      | Einstiegspunkt, steuert den Ablauf                  |
| `config.py`    | Einstellungen, lädt `.env`                          |
| `location.py`  | Stadtname → Koordinaten (Nominatim/OpenStreetMap)   |
| `weather.py`   | Wetterdaten abrufen (Open-Meteo)                    |
| `gemini.py`    | KI-Wetterbericht via Google Gemini                  |
| `icons.py`     | Wettercodes → Text & Emoji                          |
| `utils.py`     | Ausgabe-Formatierung                                |
| `setup.py`     | Installiert benötigte Pakete                        |
