#!/usr/bin/env python3
"""Calculate portfolio performance using local USD quotes."""

import csv
import re
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
REPORT = FOLDER / "portfolio_summary.csv"


def price(text):
    # Keep monetary input in cents without binary floating-point rounding.
    if not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,2})?", text) or Decimal(text) <= 0:
        raise ValueError("Use a positive USD price with up to two decimal places.")
    return Decimal(text)


def load_prices(path):
    quotes = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            ticker = (row.get("ticker") or "").strip().upper()
            if not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,9}", ticker) or ticker in quotes:
                raise ValueError("Check for invalid or duplicate tickers in prices.csv.")
            quotes[ticker] = price((row.get("price_usd") or "").strip())
    if not quotes:
        raise ValueError("No prices found in prices.csv.")
    return quotes


def read_positions(quotes):
    positions = {}
    print("Available symbols |", " ".join(sorted(quotes)))
    while True:
        symbol = input("Ticker (Enter to finish) > ").strip().upper()
        if not symbol:
            return positions
        if symbol not in quotes:
            print("Choose a ticker from the list.")
            continue
        try:
            buy = price(input("Buy price per share in USD > ").strip())
            count = input("Number of shares > ").strip()
            if not re.fullmatch(r"[0-9]{1,9}", count) or int(count) == 0:
                raise ValueError("Enter a positive whole number of shares.")
        except ValueError as error:
            print(error, "Please re-enter the holding.")
            continue
        # Preserve each purchase so repeated tickers contribute to the cost basis.
        positions.setdefault(symbol, []).append((buy, int(count)))


def summarize(positions, quotes):
    rows = []
    total_cost = total_value = 0
    for symbol, purchases in positions.items():
        shares = sum(qty for buy, qty in purchases)
        cost = sum(buy * qty for buy, qty in purchases)
        value = quotes[symbol] * shares
        rows.append((symbol, shares, cost / shares, quotes[symbol], cost, value))
        total_cost += cost
        total_value += value
    if rows:
        # The portfolio return uses total invested capital as its denominator.
        rows.append(("TOTAL", "", None, None, total_cost, total_value))
    return rows


def export(rows, path):
    headings = ["Ticker", "Shares", "Avg buy", "Quote", "Invested", "Value", "P/L", "Return %"]
    table = [headings]
    for symbol, shares, average, quote, cost, value in rows:
        profit = value - cost
        amounts = [average, quote, cost, value, profit, profit * 100 / cost]
        table.append([symbol, str(shares)] + [
            "" if amount is None else f"{amount:.2f}" for amount in amounts
        ])

    widths = [max(map(len, column)) for column in zip(*table)]
    for row in table:
        if row is table[-1]:
            print("-" * (sum(widths) + 2 * (len(widths) - 1)))
        print("  ".join(cell.rjust(width) for cell, width in zip(row, widths)))

    # Replace the previous snapshot only after the new report is written.
    temp = path.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file, lineterminator="\n").writerows(table)
    temp.replace(path)

    # Keep earlier runs in a separate local log, with one timestamp per run.
    history = path.with_name("portfolio_history.csv")
    timestamp = datetime.now(timezone.utc).isoformat()
    with history.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        if file.tell() == 0:
            writer.writerow(["Run UTC"] + headings)
        for row in table[1:]:
            writer.writerow([timestamp] + row)


def main():
    print("PORTFOLIO  |  USD  |  Offline sample prices from prices.csv")
    quotes = load_prices(FOLDER / "prices.csv")
    positions = read_positions(quotes)
    if not positions:
        print("No holdings entered. Report unchanged.")
        return
    export(summarize(positions, quotes), REPORT)
    print("Saved", REPORT.name)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nInput cancelled.")
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(f"Portfolio error | {error}")
