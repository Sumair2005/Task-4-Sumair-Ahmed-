import argparse
import json
import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


API_URL = "https://api.coingecko.com/api/v3/coins/markets"


def load_config(config_path):
    if not config_path:
        return {}

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with path.open("r", encoding="utf-8") as config_file:
        return json.load(config_file)


def verify_requirements():
    if requests is None:
        raise RuntimeError("The 'requests' package is required. Install it with: pip install -r requirements.txt")


def fetch_crypto_data(coins, currency="usd"):
    verify_requirements()
    params = {
        "vs_currency": currency,
        "ids": ",".join(coins),
        "order": "market_cap_desc",
        "sparkline": "false",
    }
    response = requests.get(API_URL, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def format_value(value, precision=2, currency="usd"):
    if value is None:
        return "N/A"
    if currency == "usd":
        return f"${value:,.{precision}f}"
    return f"{value:,.{precision}f} {currency.upper()}"


def format_change(value):
    if value is None:
        return "N/A"
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.2f}%"


def clear_console():
    os.system("cls" if os.name == "nt" else "clear")


def print_dashboard(coins_data, currency, last_updated):
    header = "CRYPTO API DASHBOARD"
    timestamp = f"Last update: {last_updated}"
    print("=" * 80)
    print(f"{header:^80}")
    print(f"{timestamp:^80}")
    print("=" * 80)
    print(
        f"{'Name':<20} {'Symbol':<8} {'Price':>14} {'24h Change':>12} {'Market Cap':>18} {'High/Low 24h':>20}"
    )
    print("-" * 80)

    for coin in coins_data:
        name = coin.get("name", "?")
        symbol = coin.get("symbol", "?").upper()
        price = format_value(coin.get("current_price"), currency=currency)
        change = format_change(coin.get("price_change_percentage_24h"))
        market_cap = format_value(coin.get("market_cap"), precision=0, currency=currency)
        high_low = f"{format_value(coin.get('high_24h'), currency=currency)} / {format_value(coin.get('low_24h'), currency=currency)}"
        print(f"{name:<20} {symbol:<8} {price:>14} {change:>12} {market_cap:>18} {high_low:>20}")

    print("=" * 80)


def print_ascii_chart(coins_data):
    print("PRICE CHART (ASCII)")
    values = [coin.get("current_price", 0) for coin in coins_data]
    max_price = max(values) if values else 0
    width = 40

    for coin in coins_data:
        symbol = coin.get("symbol", "?").upper()
        price = coin.get("current_price", 0)
        bar_length = int((price / max_price) * width) if max_price > 0 else 0
        bar = "#" * bar_length
        print(f"{symbol:>6} | {bar:<40} | {format_value(price)}")

    print("=" * 80)


def show_plot(coins_data, currency):
    if plt is None:
        print("matplotlib not installed. Install it with 'pip install matplotlib' to view charts.")
        return

    symbols = [coin.get("symbol", "?").upper() for coin in coins_data]
    prices = [coin.get("current_price", 0) for coin in coins_data]
    changes = [coin.get("price_change_percentage_24h", 0) for coin in coins_data]

    fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(10, 8), constrained_layout=True)
    axes[0].bar(symbols, prices, color="#4C9F70")
    axes[0].set_title("Current Price")
    axes[0].set_ylabel(f"Price ({currency.upper()})")

    axes[1].bar(symbols, changes, color=["#2B7CE9" if change >= 0 else "#E92B2B" for change in changes])
    axes[1].set_title("24h Price Change")
    axes[1].set_ylabel("Change (%)")

    fig.suptitle("Cryptocurrency Dashboard", fontsize=16)
    plt.show()


def run_dashboard(coins, currency, refresh_interval, show_plot_flag, ascii_chart):
    stop_event = threading.Event()
    refresh_interval = max(0, refresh_interval)

    try:
        while not stop_event.is_set():
            try:
                coins_data = fetch_crypto_data(coins, currency)
                last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                clear_console()
                print_dashboard(coins_data, currency, last_updated)
                if ascii_chart:
                    print_ascii_chart(coins_data)
                if show_plot_flag:
                    show_plot(coins_data, currency)
            except Exception as exc:
                print(f"Error fetching data: {exc}")

            if refresh_interval == 0:
                break

            print(f"Refreshing in {refresh_interval} seconds. Press Ctrl+C to stop.")
            for _ in range(refresh_interval):
                if stop_event.is_set():
                    break
                time.sleep(1)
    except KeyboardInterrupt:
        print("\nDashboard stopped by user.")


def parse_arguments():
    parser = argparse.ArgumentParser(description="API Data Dashboard for cryptocurrency prices.")
    parser.add_argument("--config", help="Path to JSON config file", default=None)
    parser.add_argument("--coins", help="Comma-separated coin IDs (e.g. bitcoin,ethereum)", default="bitcoin,ethereum,litecoin")
    parser.add_argument("--currency", help="Currency code (usd, eur, gbp)", default="usd")
    parser.add_argument("--refresh-interval", type=int, help="Refresh interval in seconds (0 for one-time fetch)", default=60)
    parser.add_argument("--plot", action="store_true", help="Display charts using matplotlib")
    parser.add_argument("--ascii-chart", action="store_true", help="Show a terminal-based ASCII price chart")
    parser.add_argument("--once", action="store_true", help="Fetch once and exit")
    return parser.parse_args()


def main():
    args = parse_arguments()
    config = {}
    if args.config:
        config = load_config(args.config)

    coins = config.get("coins", [coin.strip() for coin in args.coins.split(",") if coin.strip()])
    currency = config.get("currency", args.currency)
    refresh_interval = config.get("refresh_interval", args.refresh_interval)
    show_plot_flag = config.get("show_plot", args.plot)
    ascii_chart = config.get("ascii_chart", args.ascii_chart)

    if args.once:
        refresh_interval = 0

    if not coins:
        raise ValueError("At least one coin ID must be provided.")

    run_dashboard(coins, currency, refresh_interval, show_plot_flag, ascii_chart)


if __name__ == "__main__":
    main()
