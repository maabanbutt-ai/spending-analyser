"""Spending Analyser: reads a bank CSV and reports on spending."""

import csv
import sys

# Each category and the keywords that belong to it.
# Categories are checked from top to bottom, and the first match wins.
# Entertainment comes before Transport so that "NETFLIX" (which contains "TFL")
# can never end up in Transport.
CATEGORIES = [
    ("Entertainment", ["NETFLIX", "SPOTIFY"]),
    ("Food & Drink", ["TESCO", "SAINSBURY", "ALDI", "LIDL", "PRET", "COSTA", "WAGAMAMA"]),
    ("Transport", ["TFL TRAVEL", "TRAINLINE", "UBER"]),
    ("Bills", ["OCTOPUS ENERGY", "THAMES WATER", "THREE MOBILE"]),
    ("Shopping", ["AMAZON", "CURRYS", "BOOTS"]),
]


def categorise(description):
    """Return the category for a description, or "Other" if no keyword matches."""
    text = description.upper()
    for category, keywords in CATEGORIES:
        for keyword in keywords:
            if keyword in text:
                return category
    return "Other"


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
