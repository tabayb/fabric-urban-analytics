# Great Expectations & Telegram Bot Integration

## Overview

This integration extends the Microsoft Fabric Urban Analytics project with automated data quality validation using Great Expectations and an interactive Telegram bot.

Users can trigger data quality checks on demand and receive a detailed validation report directly in Telegram.

## Architecture

```text
Microsoft Fabric Lakehouse
          |
    Silver Delta Table
          |
    Parquet Export
          |
    Pandas DataFrame
          |
    Great Expectations
          |
    Validation Report
          |
     Telegram Bot
```

## Technology Stack

- Microsoft Fabric Lakehouse
- Apache Spark / PySpark
- Python 3.13
- Great Expectations 1.25
- Pandas
- PyArrow
- Telegram Bot API
- Python Dotenv

## Data Source

The integration uses a random sample of 10,000 records exported from the `silver_taxi_trips_v2` Delta table in Microsoft Fabric.

The original Silver dataset contains 8,221,923 records.

The sample is generated using PySpark with a fixed random seed for reproducibility.

## Data Quality Expectations

| Column | Validation rule |
|---|---|
| passenger_count | Not null |
| tpep_pickup_datetime | Not null |
| tpep_dropoff_datetime | Not null |
| trip_distance | Non-negative values |
| trip_distance | Mean between 0 and 100 |
| trip_distance | Quantile distribution validation |
| trip_duration_minutes | Strictly greater than zero |
| PULocationID | Between 1 and 265 |

## Validation Results

| Metric | Result |
|---|---:|
| Records evaluated | 10,000 |
| Total expectations | 8 |
| Passed expectations | 6 |
| Failed expectations | 2 |
| Expectation success rate | 75% |

### Detected Data Quality Issues

- Missing passenger count: 2,746 records (27.46%).
- Non-positive trip duration: 153 records (1.53%).

The validation process identifies and reports data quality issues without modifying or deleting source records.

## Project Structure

```text
great_expectations/
├── bot.py
├── quality_checks.py
├── requirements.txt
├── .env.example
├── .python-version
└── README.md
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Dataset Preparation

Run the following code in a Microsoft Fabric Spark Notebook connected to the Lakehouse:

```python
from pyspark.sql.functions import rand

df_silver = spark.read.table("silver_taxi_trips_v2")

df_sample = (
    df_silver
    .orderBy(rand(seed=42))
    .limit(10000)
    .toPandas()
)

df_sample.to_parquet(
    "/lakehouse/default/Files/taxi_quality_sample.parquet",
    index=False
)
```

Download the generated Parquet file and place it in the integration directory.

## Configuration

Create a local environment file:

```bash
cp .env.example .env
```

Set the Telegram Bot API token obtained from BotFather:

```text
TELEGRAM_BOT_TOKEN=your_bot_token
```

## Usage

Run standalone data quality validation:

```bash
python quality_checks.py
```

Start the Telegram bot:

```bash
python bot.py
```

Available Telegram commands:

- `/start` — Initialize interaction with the bot.
- `/check_quality` — Execute data quality validation and receive a detailed report.

## Security

The Telegram API token, virtual environment, and local dataset are excluded from version control.

## Current Limitations

- Validation operates on an exported local snapshot rather than a live OneLake connection.
- Statistical thresholds are preliminary demonstration thresholds.
- The Telegram bot runs locally using polling.

## Future Improvements

- Direct OneLake connectivity.
- Automated dataset refresh.
- Historical validation results and monitoring.
- Configurable business-specific quality thresholds.
- Production deployment with access control.

## Author

Abay Turar

Microsoft Fabric Urban Analytics | Data Engineering | Itransition Internship