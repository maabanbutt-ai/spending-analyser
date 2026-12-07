# Spending Analyser

Reads your bank transactions and shows where your money goes, flagging unusually large payments.

## Example output

This is the real output from running it on `sample_transactions.csv`:

```
Number of transactions: 60

Spending by category:
Shopping       £749.11
Food & Drink   £628.66
Transport      £463.05
Bills          £269.00
Entertainment  £45.96

Unusual payments (more than 3x their category average):
21/10/2026  CURRYS PC WORLD  £649.00  (Shopping average £124.85)
16/11/2026  TRAINLINE  £312.40  (Transport average £28.94)
```

## How to run it

You need Python 3. No extra packages are required.

1. Open a terminal in this folder.
2. Run the tool on a CSV file:

   ```
   python spending.py sample_transactions.csv
   ```

3. To run the tests:

   ```
   python -m unittest
   ```

The CSV must have the columns `Date,Description,Amount`, with dates as `DD/MM/YYYY`. Negative amounts are spending; positive amounts (income) are ignored.

## Data handling

Uses fake sample data only. Real bank files are blocked from Git by .gitignore.

## Built with Claude Code

### What I decided

<!-- Fill in yourself -->

### What I tested

<!-- Fill in yourself -->

### What I changed

<!-- Fill in yourself -->
