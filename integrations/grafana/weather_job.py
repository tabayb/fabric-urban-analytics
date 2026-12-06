import requests
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

load_dotenv()

API_URL = "https://api.open-meteo.com/v1/forecast"


def extract_weather():
    params = {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "timezone": "GMT"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()

def enrich_weather(weather_data):
    current = weather_data["current"]

    temperature = current["temperature_2m"]
    apparent_temperature = current["apparent_temperature"]

    enriched_data = {
        "timestamp": current["time"],
        "city": "New York",
        "country": "US",
        "temperature_c": temperature,
        "temperature_f": round(temperature * 9 / 5 + 32, 2),
        "humidity": current["relative_humidity_2m"],
        "apparent_temperature": apparent_temperature,
        "feels_like_difference": round(
            temperature - apparent_temperature, 2
        ),
        "precipitation": current["precipitation"],
        "wind_speed": current["wind_speed_10m"],
        "weather_code": current["weather_code"],
        "weather_condition": get_weather_condition(
            current["weather_code"]
        ),
        "temperature_category": get_temperature_category(
            temperature
        )  
    }

    return enriched_data

def load_weather(data):
    token = os.getenv("INFLUXDB_TOKEN")

    if not token:
        raise ValueError("InfluxDB token is missing")

    timestamp = datetime.fromisoformat(
        data["timestamp"]
    ).replace(tzinfo=timezone.utc)

    point = (
        Point("weather_observations")
        .tag("city", data["city"])
        .tag("country", data["country"])
        .field("temperature_c", data["temperature_c"])
        .field("temperature_f", data["temperature_f"])
        .field("humidity", data["humidity"])
        .field("apparent_temperature", data["apparent_temperature"])
        .field("feels_like_difference", data["feels_like_difference"])
        .field("precipitation", data["precipitation"])
        .field("wind_speed", data["wind_speed"])
        .field("weather_code", data["weather_code"])
        .field("weather_condition", data["weather_condition"])
        .field("temperature_category", data["temperature_category"])
        .time(timestamp)
    )

    with InfluxDBClient(
        url="http://localhost:8086",
        token=token,
        org="urban_analytics"
    ) as client:

        write_api = client.write_api(
            write_options=SYNCHRONOUS
        )

        write_api.write(
            bucket="weather",
            record=point
        )

    print(f"Weather data saved: {timestamp}")

def get_weather_condition(code):
    if code == 0:
        return "Clear sky"
    elif code in [1, 2, 3]:
        return "Cloudy"
    elif code in [45, 48]:
        return "Fog"
    elif code in [51, 53, 55, 56, 57]:
        return "Drizzle"
    elif code in [61, 63, 65, 66, 67, 80, 81, 82]:
        return "Rain"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "Snow"
    elif code in [95, 96, 99]:
        return "Thunderstorm"
    else:
        return "Unknown"

def get_temperature_category(temperature):
    if temperature < 0:
        return "Freezing"
    elif temperature < 10:
        return "Cold"
    elif temperature < 20:
        return "Mild"
    elif temperature < 30:
        return "Warm"
    else:
        return "Hot"

if __name__ == "__main__":
    weather_data = extract_weather()

    enriched_data = enrich_weather(weather_data)

    load_weather(enriched_data)