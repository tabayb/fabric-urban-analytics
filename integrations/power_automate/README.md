# Power Automate & Dropbox API Integration

## Overview

This integration extends the Microsoft Fabric Urban Analytics project with automated analytical reporting using Dropbox REST API, Microsoft Power Automate, and Outlook.

The solution generates JSON reports from real NYC Taxi Gold Layer data, uploads them programmatically to Dropbox, and automatically delivers formatted HTML reports by email.

## Architecture

```text
Microsoft Fabric Gold Layer
          |
PySpark Notebook
          |
Data Filtering & Validation
          |
JSON Export to OneLake
          |
Local Python Upload Script
          |
Dropbox REST API
          |
Power Automate Cloud Flow
          |
JSON Decoding & Parsing
          |
HTML Table Generation
          |
Outlook Email Delivery
```

## Technology Stack

- Microsoft Fabric
- PySpark
- OneLake
- Python
- Dropbox REST API
- OAuth 2.0
- Microsoft Power Automate
- Outlook.com
- JSON and JSON Schema
- HTML
- Requests
- Python-dotenv

## Data Source

The report uses the following Gold Layer table:

`gold_fact_taxi_daily_ready`

The data is filtered by a configurable reporting period and aggregated by trip date and pickup location.

| Parameter | Value |
|---|---|
| Reporting period | June 1–30, 2025 |
| Total analytical records | 7,364 |
| Selected columns | 6 |
| Missing values | 0 |
| Exported file size | Approximately 1.70 MiB |

## JSON Report Generation

The Fabric Spark Notebook performs:

- Date-based filtering.
- Column selection.
- Numerical rounding.
- NULL value validation.
- Deterministic sorting.
- JSON serialization.
- Report metadata generation.
- File export to OneLake.

The generated JSON contains the report date, reporting period, data source, total record count, and analytical records.

## Dropbox API Integration

The Python upload script uses the Dropbox REST API endpoint:

`https://content.dropboxapi.com/2/files/upload`

Features:

- OAuth 2.0 bearer token authentication.
- Binary file upload.
- Unique timestamp-based filenames.
- Automatic filename conflict handling.
- HTTP error handling.
- Request timeout configuration.

Reports are uploaded to:

`/NYC_Taxi_Reports/`

## Power Automate Cloud Flow

Flow name: **NYC Taxi Automated Report**

| Step | Action |
|---|---|
| 1 | When a file is created (properties only) |
| 2 | Get file content |
| 3 | Parse JSON |
| 4 | Create HTML table |
| 5 | Send an email (V2) |

### Binary Content Conversion

Dropbox returns file content as a binary payload. The following expression decodes the payload and converts it into a JSON object:

```text
json(base64ToString(body('Get_file_content')?['$content']))
```

### HTML Report Generation

The first five analytical records are selected using:

```text
take(body('Parse_JSON')?['data'], 5)
```

The email subject is generated dynamically:

```text
concat('NYC Taxi Analytics Report - ', body('Parse_JSON')?['report_date'])
```

The formatted email includes:

- Report date.
- Reporting period.
- Data source.
- Total record count.
- HTML table containing the first five records.

## Installation

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure environment variables:

```bash
cp .env.example .env
```

Provide a valid Dropbox access token in the local `.env` file.

The Dropbox application requires the `files.content.write` permission.

## Execution

1. Generate the JSON report using the Fabric Notebook.
2. Download the generated report from OneLake.
3. Place the report in the integration directory.
4. Configure and enable the Power Automate Cloud Flow.
5. Run the upload script:

```bash
python upload_report.py
```

Power Automate automatically detects the uploaded file, parses its contents, generates an HTML table, and sends an email.

## Testing Results

The integration was successfully tested using both synthetic test data and real Microsoft Fabric analytical data.

- Dropbox REST API upload: Passed.
- Automatic file creation trigger: Passed.
- File content retrieval: Passed.
- Base64 decoding: Passed.
- JSON parsing: Passed.
- HTML table generation: Passed.
- Email delivery: Passed.

The final analytical report contained 7,364 records from the Fabric Gold Layer.

## Security

- API credentials are stored in environment variables.
- Access tokens are excluded from version control.
- Dropbox API permissions are limited to the required operations.
- Reports are stored in a private Dropbox folder.

## Current Limitations

- The Dropbox API uses a short-lived access token.
- The generated OneLake report is manually transferred to the local environment before API upload.
- The report is collected on the Spark driver before serialization, which is suitable for the current dataset but not intended for very large exports.
- Dedicated mobile push notifications were not implemented. Microsoft Teams authentication was blocked by Office 365 licensing restrictions, and the alternative Gmail mobile notification was not successfully verified.
- Email delivery uses Outlook.com because the default personal Gmail connector is incompatible with Dropbox in the same Cloud Flow.

## Future Improvements

- Implement automatic OAuth token refresh.
- Integrate Dropbox API upload directly into the Fabric Notebook.
- Parameterize report generation and file selection.
- Implement a dedicated mobile notification service.
- Add retry policies and operational monitoring.

## Author

Abay Turar

Microsoft Fabric Urban Analytics | Data Engineering | Itransition Internship