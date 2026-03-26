"""
weather.py - Module de gestion de la météo
Intégration avec l'API OpenWeatherMap
"""

import requests
import os
from datetime import datetime
from typing import Optional, Dict
from dotenv import load_dotenv

# Chargement des variables d'environnement
load_dotenv()

# Configuration API
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
WEATHER_API_URL = "http://api.openweathermap.org/data/2.5/weather"
FORECAST_API_URL = "http://api.openweathermap.org/data/2.5/forecast"

# Emojis météo
WEATHER_EMOJIS = {
    "clear": "☀️",
    "clouds": "☁️",
    "rain": "🌧️",
    "drizzle": "🌦️",
    "thunderstorm": "⛈️",
    "snow": "❄️",
    "mist": "🌫️",
    "fog": "🌫️",
    "haze": "🌫️",
    "smoke": "💨",
    "default": "🌡️"
}

def is_weather_configured() -> bool:
    """
    Vérifie si l'API météo est configurée
    
    Returns:
        bool: True si la clé API est présente
    """
    return WEATHER_API_KEY is not None and WEATHER_API_KEY != ""

def get_weather_emoji(weather_condition: str) -> str:
    """
    Retourne l'emoji correspondant à la condition météo
    
    Args:
        weather_condition (str): Condition météo (ex: "clear", "rain")
    
    Returns:
        str: Emoji correspondant
    """
    condition_lower = weather_condition.lower()
    
    for key, emoji in WEATHER_EMOJIS.items():
        if key in condition_lower:
            return emoji
    
    return WEATHER_EMOJIS["default"]

def get_current_weather(city: str, country_code: str = None) -> Dict:
    """
    Récupère la météo actuelle pour une ville
    
    Args:
        city (str): Nom de la ville
        country_code (str): Code pays (optionnel, ex: "FR")
    
    Returns:
        Dict: Données météo ou message d'erreur
    """
    if not is_weather_configured():
        return {
            "success": False,
            "error": "API météo non configurée. Ajoute WEATHER_API_KEY dans .env"
        }
    
    try:
        # Construction de la requête
        query = f"{city}"
        if country_code:
            query = f"{city},{country_code}"
        
        params = {
            "q": query,
            "appid": WEATHER_API_KEY,
            "units": "metric",  # Celsius
            "lang": "fr"        # Langue française
        }
        
        # Appel API
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            # Extraction des données
            weather_data = {
                "success": True,
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": round(data["main"]["temp"]),
                "feels_like": round(data["main"]["feels_like"]),
                "min_temp": round(data["main"]["temp_min"]),
                "max_temp": round(data["main"]["temp_max"]),
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "description": data["weather"][0]["description"],
                "condition": data["weather"][0]["main"],
                "wind_speed": data["wind"]["speed"],
                "clouds": data["clouds"]["all"],
                "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M"),
                "sunset": datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M"),
                "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M")
            }
            return weather_data
        else:
            # Gestion des erreurs
            error_msg = data.get("message", "Ville non trouvée")
            return {
                "success": False,
                "error": f"❌ {error_msg.capitalize()}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "⏰ Délai d'attente dépassé. Vérifie ta connexion internet."
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"🔌 Erreur de connexion : {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"⚠️ Erreur inattendue : {str(e)}"
        }

def get_weather_forecast(city: str, days: int = 5) -> Dict:
    """
    Récupère les prévisions météo pour les prochains jours
    
    Args:
        city (str): Nom de la ville
        days (int): Nombre de jours (max 5)
    
    Returns:
        Dict: Prévisions météo
    """
    if not is_weather_configured():
        return {
            "success": False,
            "error": "API météo non configurée"
        }
    
    try:
        params = {
            "q": city,
            "appid": WEATHER_API_KEY,
            "units": "metric",
            "lang": "fr",
            "cnt": days * 8  # 8 prévisions par jour (toutes les 3h)
        }
        
        response = requests.get(FORECAST_API_URL, params=params, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            forecasts = []
            seen_dates = set()
            
            for item in data["list"]:
                date = datetime.fromtimestamp(item["dt"]).strftime("%d/%m")
                
                # Une prévision par jour
                if date not in seen_dates and len(forecasts) < days:
                    seen_dates.add(date)
                    forecasts.append({
                        "date": date,
                        "day": datetime.fromtimestamp(item["dt"]).strftime("%A"),
                        "temp": round(item["main"]["temp"]),
                        "description": item["weather"][0]["description"],
                        "condition": item["weather"][0]["main"],
                        "humidity": item["main"]["humidity"]
                    })
            
            return {
                "success": True,
                "city": data["city"]["name"],
                "country": data["city"]["country"],
                "forecasts": forecasts
            }
        else:
            return {
                "success": False,
                "error": "Impossible de récupérer les prévisions"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur : {str(e)}"
        }

def format_weather_message(weather_data: Dict) -> str:
    """
    Formate les données météo en message lisible
    
    Args:
        weather_data (Dict): Données météo
    
    Returns:
        str: Message formaté
    """
    if not weather_data["success"]:
        return weather_data["error"]
    
    emoji = get_weather_emoji(weather_data["condition"])
    
    message = f"""
{emoji} **Météo à {weather_data['city']} ({weather_data['country']})** {emoji}

🌡️ **Température** : {weather_data['temperature']}°C
🤔 **Ressenti** : {weather_data['feels_like']}°C
📊 **Min/Max** : {weather_data['min_temp']}°C / {weather_data['max_temp']}°C

☁️ **Conditions** : {weather_data['description'].capitalize()}
💧 **Humidité** : {weather_data['humidity']}%
🌬️ **Vent** : {weather_data['wind_speed']} m/s
☁️ **Nuages** : {weather_data['clouds']}%

🌅 **Lever du soleil** : {weather_data['sunrise']}
🌇 **Coucher du soleil** : {weather_data['sunset']}

📅 **Mis à jour** : {weather_data['timestamp']}
"""
    return message.strip()

def format_forecast_message(forecast_data: Dict) -> str:
    """
    Formate les prévisions météo en message lisible
    
    Args:
        forecast_data (Dict): Données de prévisions
    
    Returns:
        str: Message formaté
    """
    if not forecast_data["success"]:
        return forecast_data["error"]
    
    message = f"📅 **Prévisions météo pour {forecast_data['city']}**\n\n"
    
    for forecast in forecast_data["forecasts"]:
        emoji = get_weather_emoji(forecast["condition"])
        day_name = forecast["day"].capitalize()
        message += f"{emoji} **{day_name}** {forecast['date']}\n"
        message += f"   🌡️ {forecast['temp']}°C - {forecast['description'].capitalize()}\n"
        message += f"   💧 Humidité : {forecast['humidity']}%\n\n"
    
    return message.strip()

def get_weather_with_context(city: str, include_forecast: bool = False) -> str:
    """
    Fonction principale pour obtenir la météo avec contexte
    
    Args:
        city (str): Nom de la ville
        include_forecast (bool): Inclure les prévisions
    
    Returns:
        str: Message météo formaté
    """
    if not city:
        return "📍 Pour connaître la météo, indique-moi d'abord ta ville (ex: « Je suis à Paris »)"
    
    # Météo actuelle
    current = get_current_weather(city)
    
    if not current["success"]:
        return current["error"]
    
    result = format_weather_message(current)
    
    # Prévisions si demandé
    if include_forecast:
        forecast = get_weather_forecast(city, days=3)
        if forecast["success"]:
            result += "\n\n" + format_forecast_message(forecast)
    
    return result