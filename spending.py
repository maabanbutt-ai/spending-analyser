"""Spending Analyser: reads a bank CSV and reports on spending."""

import csv
import sys
from decimal import Decimal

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


def category_totals(transactions):
    """Add up the spending in each category. Income (positive amounts) is skipped.

    Totals are returned as positive numbers, e.g. Decimal("12.50") for £12.50 spent.
    """
    totals = {}
    for row in transactions:
        amount = Decimal(row["Amount"])
        if amount >= 0:
            continue  # income, not spending
        category = categorise(row["Description"])
        totals[category] = totals.get(category, Decimal("0")) + -amount
    return totals


def format_totals(totals):
    """Turn the totals into lines of text, biggest first, e.g. "Bills  £269.00"."""
    width = max(len(name) for name in totals) + 2
    biggest_first = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [f"{name:<{width}}£{amount:,.2f}" for name, amount in biggest_first]


def main():
    if len(sys.argv) != 2:
        print("Usage: python spending.py <file.csv>")
        sys.exit(1)
    transactions = read_transactions(sys.argv[1])
    print(f"Number of transactions: {len(transactions)}")
    print()
    print("Spending by category:")
    for line in format_totals(category_totals(transactions)):
        print(line)


if __name__ == "__main__":
    main()
