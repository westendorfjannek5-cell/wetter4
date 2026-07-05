"""
Installiert alle für die Wetter-App benötigten Pakete.
"""

import subprocess
import sys
import os


def main():
    req_file = os.path.join(os.path.dirname(__file__), "requirements.txt")

    print("Installiere benötigte Pakete...\n")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])

    print("\nAlle Pakete wurden erfolgreich installiert!")

    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        print(
            "\nHinweis: Erstelle noch eine Datei '.env' im selben Ordner mit deinem\n"
            "Gemini-API-Key, sonst läuft die App ohne KI-Bericht:\n\n"
            "    GEMINI_API_KEY=AQ.Ab8RN6IatonyP8RJLiRQGJr8BnM6WlOs-_u4JEHU3zykwCVP6A\n"
        )

    print("Jetzt kannst du die App mit 'python main.py' starten.")


if __name__ == "__main__":
    main()
