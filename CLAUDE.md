# Spending Analyser

Command-line Python tool: reads a CSV (`Date,Description,Amount`), sorts spending into categories by keyword, prints category totals, and flags payments over 3x their category's average.

## Rules
- Python standard library only. Use `Decimal` for money.
- Dates are `DD/MM/YYYY`. Negative amounts = spending; positive = income (ignored).
- Keyword matching: anywhere in the description, ignoring case; no match = "Other".
- Use British English in output and docs.
- Never commit real bank data: files named `real_*` are git-ignored on purpose.
- User is a beginner: explain each change in plain words.

## Gotcha
- Substring matching can misfire: "TFL" matches "NETFLIX". Use specific keywords (e.g. "TFL TRAVEL") or check Entertainment before Transport.

## Files
- `sample_transactions.csv`: 60 fake transactions (Oct–Nov 2026). Exactly 2 should be flagged: CURRYS PC WORLD £649.00 and TRAINLINE £312.40.

## Run / test
- `python spending.py sample_transactions.csv`
- `python -m unittest`
