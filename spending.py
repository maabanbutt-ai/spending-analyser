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


def spending(transactions):
    """Give back (row, category, amount spent) for each payment, skipping income.

    The amount is turned positive, e.g. Decimal("12.50") for £12.50 spent.
    """
    result = []
    for row in transactions:
        amount = Decimal(row["Amount"])
        if amount < 0:
            result.append((row, categorise(row["Description"]), -amount))
    return result


def category_totals(transactions):
    """Add up the spending in each category."""
    totals = {}
    for _, category, amount in spending(transactions):
        totals[category] = totals.get(category, Decimal("0")) + amount
    return totals


def find_unusual(transactions):
    """Find payments more than 3 times the average payment in their category.

    Gives back a list of (row, category, category average), in file order.
    """
    payments = spending(transactions)
    totals = category_totals(transactions)
    counts = {}
    for _, category, _ in payments:
        counts[category] = counts.get(category, 0) + 1

    flagged = []
    for row, category, amount in payments:
        average = totals[category] / counts[category]
        if amount > 3 * average:
            flagged.append((row, category, average))
    return flagged


def money_column(amounts):
    """Turn amounts into text like "£  45.96", padded so the £ signs and the
    decimal points all line up when printed one under another."""
    numbers = [f"{amount:,.2f}" for amount in amounts]
    width = max(len(number) for number in numbers)
    return [f"£{number:>{width}}" for number in numbers]


def make_table(headings, columns, money_columns):
    """Lay out columns of text as a table with a heading row and a dashed line.

    `columns` is a list of columns, each a list of cells (top to bottom).
    Columns whose position is in `money_columns` are lined up on the right;
    the rest are lined up on the left.
    """
    widths = [
        max(len(heading), *(len(cell) for cell in column))
        for heading, column in zip(headings, columns)
    ]

    def line(cells):
        parts = []
        for position, (cell, width) in enumerate(zip(cells, widths)):
            if position in money_columns:
                parts.append(cell.rjust(width))
            else:
                parts.append(cell.ljust(width))
        return "  ".join(parts).rstrip()

    rows = [line(cells) for cells in zip(*columns)]
    dashes = "  ".join("-" * width for width in widths)
    return [line(headings), dashes] + rows


def format_unusual(flagged):
    """Turn flagged payments into a table of lines, or "None found."."""
    if not flagged:
        return ["None found."]
    return make_table(
        ["Date", "Description", "Amount", "Category", "Category average"],
        [
            [row["Date"] for row, _, _ in flagged],
            [row["Description"] for row, _, _ in flagged],
            money_column([-Decimal(row["Amount"]) for row, _, _ in flagged]),
            [category for _, category, _ in flagged],
            money_column([average for _, _, average in flagged]),
        ],
        money_columns={2, 4},
    )


def format_totals(totals):
    """Turn the totals into a table of lines, biggest first."""
    biggest_first = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return make_table(
        ["Category", "Amount"],
        [
            [name for name, _ in biggest_first],
            money_column([amount for _, amount in biggest_first]),
        ],
        money_columns={1},
    )


def print_heading(text):
    """Print a heading with a line of "=" underneath it."""
    print(text)
    print("=" * len(text))


def main():
    if len(sys.argv) != 2:
        print("Usage: python spending.py <file.csv>")
        sys.exit(1)
    transactions = read_transactions(sys.argv[1])
    print(f"Number of transactions: {len(transactions)}")
    print()
    print_heading("Spending by category")
    for line in format_totals(category_totals(transactions)):
        print(line)
    print()
    print_heading("Unusual payments")
    print("Payments more than 3x the average for their category:")
    print()
    for line in format_unusual(find_unusual(transactions)):
        print(line)


if __name__ == "__main__":
    main()
