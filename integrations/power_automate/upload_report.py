import os
import json
import requests

from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv


load_dotenv(Path(__file__).parent / ".env")

DROPBOX_ACCESS_TOKEN = os.getenv("DROPBOX_ACCESS_TOKEN")

if not DROPBOX_ACCESS_TOKEN:
    raise ValueError("DROPBOX_ACCESS_TOKEN is missing")


def upload_report(file_path):

    url = "https://content.dropboxapi.com/2/files/upload"

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    dropbox_path = f"/NYC_Taxi_Reports/report_{timestamp}.json"

    headers = {
        "Authorization": f"Bearer {DROPBOX_ACCESS_TOKEN}",
        "Content-Type": "application/octet-stream",
        "Dropbox-API-Arg": json.dumps({
            "path": dropbox_path,
            "mode": "add",
            "autorename": True
        })
    }

    with open(file_path, "rb") as file:
        response = requests.post(
            url,
            headers=headers,
            data=file,
            timeout=30
        )

    response.raise_for_status()

    result = response.json()

    print("Report uploaded successfully!")
    print(f"Dropbox path: {result['path_display']}")

    return result


if __name__ == "__main__":
    file_path = Path(__file__).parent / "nyc_taxi_report_2025_06.json"
    upload_report(file_path)