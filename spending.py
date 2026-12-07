"""Spending Analyser: reads a bank CSV and reports on spending."""

import csv
import sys


def read_transactions(path):
    """Read the CSV file and return a list of rows (one dict per transaction)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) != 2:
        print("Usage: python spending.py <file.csv>")
        sys.exit(1)
    transactions = read_transactions(sys.argv[1])
    print(f"Number of transactions: {len(transactions)}")


if __name__ == "__main__":
    main()
