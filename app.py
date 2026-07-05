from flask import Flask, request, jsonify, send_from_directory
from location import get_coordinates, LocationError
from weather import get_weather, get_daily_forecast_list, WeatherError
from gemini import GeminiError, generate_chat_reply
from config import GEMINI_API_KEY
import os
import requests
import time

app = Flask(__name__, static_folder='.', static_url_path='')

@app.get('/')
def index():
    return send_from_directory('.', 'index.html')

@app.post('/api/weather')
def api_weather():
    data = request.get_json(silent=True) or {}
    city = (data.get('city') or '').strip()
    if not city:
        return jsonify({'error': 'Bitte Stadt eingeben'}), 400

    try:
        lat, lon, display_name = get_coordinates(city)
        result = get_weather(lat, lon)
        days = get_daily_forecast_list(result['daily'])
        current = result['current']
        today = days[0]
        return jsonify({
            'city': display_name,
            'current': current,
            'today': today,
            'days': days,
            'has_gemini': bool(GEMINI_API_KEY),
        })
    except LocationError as exc:
        return jsonify({'error': str(exc)}), 404
    except WeatherError as exc:
        return jsonify({'error': str(exc)}), 502

@app.post('/api/chat')
def api_chat():
    data = request.get_json(silent=True) or {}
    city = (data.get('city') or '').strip()
    message = (data.get('message') or '').strip()
    if not city or not message:
        return jsonify({'error': 'Stadt und Nachricht benötigt'}), 400

    api_key = (data.get('api_key') or '').strip() or GEMINI_API_KEY
    if not api_key:
        return jsonify({'error': 'Kein Gemini-API-Key gesetzt'}), 400

    try:
        lat, lon, display_name = get_coordinates(city)
        result = get_weather(lat, lon)
        days = get_daily_forecast_list(result['daily'])
        current = result['current']
        today = days[0]
        reply = generate_chat_reply(display_name, current, today, message)
        return jsonify({'reply': reply})
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500

def _request_general_chat(api_key, prompt):
    payload = {'contents': [{'parts': [{'text': prompt}]}]}
    url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}'

    # Exponential backoff: 5s, 15s, 30s
    wait_times = [5, 15, 30]
    
    for attempt in range(len(wait_times)):
        try:
            response = requests.post(url, json=payload, timeout=30)
            if response.status_code == 429:
                if attempt < len(wait_times) - 1:
                    time.sleep(wait_times[attempt])
                    continue
                # All retries failed due to rate limit
                raise requests.exceptions.HTTPError('429 Too Many Requests')
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            if attempt < len(wait_times) - 1:
                time.sleep(wait_times[attempt])
                continue
            raise

    raise requests.exceptions.HTTPError('429 Too Many Requests')


@app.post('/api/general-chat')
def api_general_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()
    api_key = (data.get('api_key') or '').strip()
    if not message or not api_key:
        return jsonify({'error': 'Nachricht und API-Key benötigt'}), 400

    prompt = (
        'Du bist ein hilfsreicher allgemeiner KI-Chatbot. '
        'Antworte klar, kurz und freundlich auf die folgende Frage:\n\n'
        f'{message}'
    )

    try:
        result = _request_general_chat(api_key, prompt)
        reply = result['candidates'][0]['content']['parts'][0]['text'].strip()
        return jsonify({'reply': reply})
    except requests.exceptions.HTTPError as exc:
        if '429' in str(exc):
            return jsonify({
                'error': '⏳ Gemini ist gerade stark überlastet. Versuche es in ein paar Minuten erneut.',
                'retry_after': 120,
            }), 429
        return jsonify({
            'error': f'KI-Anfrage fehlgeschlagen: {exc}',
        }), 502
    except requests.exceptions.RequestException as exc:
        return jsonify({'error': f'Gemini-Anfrage fehlgeschlagen: {exc}'}), 502
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500

@app.post('/api/world-weather')
def api_world_weather():
    data = request.get_json(silent=True) or {}
    city = (data.get('city') or '').strip()
    if not city:
        return jsonify({'error': 'Bitte Stadt eingeben'}), 400

    try:
        lat, lon, display_name = get_coordinates(city)
        result = get_weather(lat, lon)
        current = result['current']
        days = get_daily_forecast_list(result['daily'])
        today = days[0]
        
        # Simplified response with only essential data
        return jsonify({
            'city': display_name,
            'current_temp': current.get('temperature_2m'),
            'feels_like': current.get('apparent_temperature'),
            'humidity': current.get('relative_humidity_2m'),
            'wind_speed': current.get('wind_speed_10m'),
            'precipitation': current.get('precipitation'),
            'today_max': today.get('temp_max'),
            'today_min': today.get('temp_min'),
            'rain_prob': today.get('precipitation_prob'),
            'forecast': [
                {
                    'day': i,
                    'max': d.get('temp_max'),
                    'min': d.get('temp_min'),
                    'rain_prob': d.get('precipitation_prob')
                }
                for i, d in enumerate(days[1:6], 1)
            ]
        })
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
