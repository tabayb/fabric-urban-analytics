# Grafana & InfluxDB Weather Analytics Integration

## Overview

This integration extends the Microsoft Fabric Urban Analytics project with automated weather data ingestion, enrichment, time-series storage, and interactive visualization.

An external Python ETL job periodically retrieves weather data for New York City from the Open-Meteo API, enriches the records, and stores them in InfluxDB. Grafana provides an interactive dashboard for weather analytics.

## Architecture

```text
Open-Meteo API
       |
Python Scheduler (15 minutes)
       |
Extract → Transform & Enrich → Load
       |
InfluxDB (Time-Series Database)
       |
Grafana Dashboard
```

## Technology Stack

- Python 3.13
- Open-Meteo API
- InfluxDB 2.7
- Grafana 12.4
- Docker & Docker Compose
- Requests
- InfluxDB Python Client
- Python Schedule
- Flux Query Language

## ETL Pipeline

### Extraction

Weather data is retrieved from the Open-Meteo API for New York City.

Source attributes include:

- Temperature
- Relative humidity
- Apparent temperature
- Precipitation
- Wind speed
- Weather code
- Weather timestamp

### Transformation and Enrichment

The pipeline adds the following attributes:

- Temperature in Fahrenheit
- Difference between actual and apparent temperature
- Human-readable weather conditions
- Temperature category
- City
- Country

Temperature categories are defined using custom analytical thresholds.

### Loading

Enriched weather records are stored in InfluxDB.

| Parameter | Value |
|---|---|
| Organization | urban_analytics |
| Bucket | weather |
| Measurement | weather_observations |
| Tags | city, country |
| Timestamp | Source weather timestamp in UTC |

The pipeline uses source timestamps rather than ingestion timestamps. Repeated writes with the same measurement, tag set, and timestamp update existing field values instead of creating independent duplicate points.

## Historical Backfill

The historical backfill process retrieves seven days of hourly weather data, providing 168 historical weather points for initial dashboard visualization.

The backfill reuses the existing enrichment and loading functions to avoid code duplication.

## Automated Scheduling

The external Python scheduler executes the ETL pipeline every 15 minutes.

Features include:

- Immediate execution on startup
- Periodic execution
- UTC execution timestamps
- Exception handling
- Execution status logging

## Grafana Dashboard

The NYC Weather Analytics dashboard contains seven panels:

| Panel | Visualization |
|---|---|
| Current Temperature | Stat |
| Weather Condition | Stat |
| Temperature Category | Stat |
| Temperature & Feels Like | Time series |
| Wind Speed | Time series |
| Relative Humidity | Time series |
| Precipitation | Time series — Bars |

The dashboard displays a rolling seven-day time range and refreshes automatically every 15 minutes.

## Project Structure

```text
grafana/
├── docker-compose.yml
├── weather_job.py
├── weather_backfill.py
├── scheduler.py
├── nyc_weather_dashboard.json
├── requirements.txt
├── .env.example
├── .python-version
└── README.md
```

## Installation and Configuration

### 1. Create a Python virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Provide values for:

```text
INFLUXDB_PASSWORD=
INFLUXDB_TOKEN=
GRAFANA_PASSWORD=
```

### 3. Start infrastructure

```bash
docker compose up -d
docker compose ps
```

Local services:

- InfluxDB: http://localhost:8086
- Grafana: http://localhost:3000

### 4. Run a single ETL execution

```bash
python weather_job.py
```

### 5. Load historical weather data

```bash
python weather_backfill.py
```

### 6. Start the periodic scheduler

```bash
python scheduler.py
```

Keep the scheduler process running to enable periodic ingestion.

## Grafana Configuration

Create an InfluxDB data source with the following settings:

| Setting | Value |
|---|---|
| Query language | Flux |
| URL | http://influxdb:8086 |
| Organization | urban_analytics |
| Default bucket | weather |
| Minimum time interval | 15m |

Generate a dedicated read-only API token in InfluxDB with access to the weather bucket and configure it in Grafana.

Import the provided `nyc_weather_dashboard.json` file and select the configured InfluxDB data source.

## Security

- Credentials are stored in a local environment file.
- Secret values are excluded from version control.
- Grafana uses a dedicated read-only API token.
- Docker services are exposed through localhost.

## Current Limitations

- The scheduler operates as a local Python process.
- Historical weather data has hourly resolution, while current weather data has 15-minute resolution.
- Precipitation values represent different accumulation intervals and should be normalized before direct comparison or aggregation.
- Weather data is provided by Open-Meteo weather models.
- The weather pipeline operates independently of Microsoft Fabric.
- Historical backfill writes records individually rather than using batch writes.

## Future Improvements

- Integration of weather data with NYC Taxi analytics in Microsoft Fabric.
- Containerized scheduler with automatic restart.
- Batch ingestion for larger historical datasets.
- Automated retries and monitoring.
- Production-grade credential management.

## Author

Abay Turar

Microsoft Fabric Urban Analytics | Data Engineering | Itransition Internship