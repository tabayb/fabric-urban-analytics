import schedule
import time
from datetime import datetime, timezone

from weather_job import (
    extract_weather,
    enrich_weather,
    load_weather
)


def run_pipeline():
    started_at = datetime.now(timezone.utc)

    print(f"[{started_at}] ETL started")

    try:
        weather_data = extract_weather()

        enriched_data = enrich_weather(weather_data)

        load_weather(enriched_data)

        print("ETL completed successfully")

    except Exception as error:
        print(f"ETL failed: {error}")

if __name__ == "__main__":
    run_pipeline()

    schedule.every(15).minutes.do(run_pipeline)

    print("Scheduler started. Interval: 15 minutes")

    while True:
        schedule.run_pending()
        time.sleep(1)