"""
Ortssuche: wandelt einen Stadtnamen in Koordinaten (Breitengrad/Längengrad) um.
"""

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderServiceError, GeocoderTimedOut

from config import GEOCODING_USER_AGENT


class LocationError(Exception):
    """Wird ausgelöst, wenn ein Ort nicht gefunden werden kann."""


def get_coordinates(city):
    """
    Sucht die Koordinaten einer Stadt.

    Gibt ein Tupel (latitude, longitude, display_name) zurück.
    Wirft LocationError, wenn der Ort nicht gefunden wurde oder
    der Geocoding-Dienst nicht erreichbar ist.
    """
    geolocator = Nominatim(user_agent=GEOCODING_USER_AGENT)

    try:
        location = geolocator.geocode(city)
    except (GeocoderServiceError, GeocoderTimedOut) as exc:
        raise LocationError(
            f"Der Geocoding-Dienst ist gerade nicht erreichbar: {exc}"
        ) from exc

    if location is None:
        raise LocationError(f"Der Ort '{city}' konnte nicht gefunden werden.")

    return location.latitude, location.longitude, location.address
