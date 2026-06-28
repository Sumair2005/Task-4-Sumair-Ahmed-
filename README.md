# API Data Dashboard

A Python dashboard that fetches cryptocurrency market data from the CoinGecko public API, displays it in a readable format, and supports automatic refresh scheduling.

## Features

- Fetch live cryptocurrency prices and market data from a free public API
- Display structured results in the terminal
- Schedule automatic refresh with a configurable interval
- Optional terminal-based ASCII price chart
- Optional matplotlib visualization for price and 24h change charts
- Configurable via CLI arguments or JSON config file

## Installation

1. Open a terminal and change to the Task 4 directory:

```bash
cd "Task 4"
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Run once

```bash
python api_dashboard.py --once
```

### Refresh every 60 seconds (default)

```bash
python api_dashboard.py
```

### Show a matplotlib chart

```bash
python api_dashboard.py --plot
```

### Show a terminal ASCII chart

```bash
python api_dashboard.py --ascii-chart
```

### Use custom coins

```bash
python api_dashboard.py --coins bitcoin,ethereum,ripple --currency usd
```

### Load configuration from JSON

```bash
python api_dashboard.py --config sample_config.json
```

## Config file example

Create a config file like `sample_config.json` and pass it with `--config`.

```json
{
  "coins": ["bitcoin", "ethereum", "litecoin"],
  "currency": "usd",
  "refresh_interval": 60,
  "show_plot": false,
  "ascii_chart": true
}
```

## Notes

- No API key is required.
- The dashboard uses the CoinGecko public markets endpoint.
- If `matplotlib` is not installed, the `--plot` option will print a message and continue showing text output.
- Use Ctrl+C to stop automatic refreshing.
