# Vault QuickSight Scraper

Automates login to an Amazon QuickSight dashboard, exports the data table as a CSV, and writes the results to `output.json`.

## Requirements

- Python 3.11+
- Google Chrome installed at `C:\Program Files\Google\Chrome\Application\chrome.exe`

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
playwright install chrome
```

### 3. Add your credentials

Copy the example env file and fill in your QuickSight login details:

```bash
copy .env.example .env
```

Open `.env` and set your credentials:

```
QUICKSIGHT_USERNAME=your_email@example.com
QUICKSIGHT_PASSWORD=your_password
```

The `.env` file is read automatically when the script runs. Never commit it to source control.

## Running

```bash
python scraper.py
```

The browser will open and navigate to the dashboard. Once the dashboard has fully loaded, press **Enter** in the terminal to continue. The script will export the data and write the results to `output.json`.

## Output

`output.json` is written to the project root. Each record has the following shape:

```json
[
  {
    "date": "2024-07-01",
    "code": "AFF009",
    "registrations": 35,
    "ftds": 6,
    "state": "TX"
  }
]
```

## Configuration

The following constants at the top of `scraper.py` can be adjusted:

| Constant | Default | Description |
|---|---|---|
| `HEADLESS` | `False` | Set to `True` to run Chrome without a visible window |
| `CLEANUP_CSV_DOWNLOADS` | `True` | Delete the intermediate CSV after processing |
| `OUTPUT_FILE` | `output.json` | Name of the output file |
