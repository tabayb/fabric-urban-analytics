import requests
from weather_job import API_URL, enrich_weather, load_weather


def extract_historical_weather():
    params = {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "GMT"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()

def backfill_weather():
    data = extract_historical_weather()
    hourly = data["hourly"]
    
    total_records = len(hourly["time"])
    
    for i in range(total_records):
        record = {
            "current": {
                "time": hourly["time"][i],
                "temperature_2m": hourly["temperature_2m"][i],
                "relative_humidity_2m": hourly["relative_humidity_2m"][i],
                "apparent_temperature": hourly["apparent_temperature"][i],
                "precipitation": hourly["precipitation"][i],
                "wind_speed_10m": hourly["wind_speed_10m"][i],
                "weather_code": hourly["weather_code"][i]
            }
        }

        enriched_data = enrich_weather(record)

        load_weather(enriched_data)

    print("Backfill completed. Total records processed:", total_records)

if __name__ == "__main__":
    backfill_weather()