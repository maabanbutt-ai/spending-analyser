This is a Spending Analyser which reads a CSV of bank transactions with columns Date, Description, Amount. It sorts spending into categories using keywords, prints the total for each category and flags any single payment that is more than 3 times the average for its category.

- Only spending (negative amounts) is counted. Income (positive amounts) is ignored.
- Anything that doesn't match a keyword goes into "Other".
- Category totals are listed biggest first, in pounds.
- It also prints how many transactions are in the file.

To run it:

```
python spending.py sample_transactions.csv
```
