import unittest
from decimal import Decimal

from spending import (
    categorise,
    category_totals,
    find_unusual,
    format_totals,
    format_unusual,
    read_transactions,
)


def make_row(description, amount):
    """Build one transaction the same way read_transactions does."""
    return {"Date": "01/10/2026", "Description": description, "Amount": amount}


class ReadTransactionsTest(unittest.TestCase):
    def test_sample_file_has_60_transactions(self):
        transactions = read_transactions("sample_transactions.csv")
        self.assertEqual(len(transactions), 60)


class CategoriseTest(unittest.TestCase):
    def test_known_keyword(self):
        self.assertEqual(categorise("TESCO STORES 2041"), "Food & Drink")

    def test_ignores_case(self):
        self.assertEqual(categorise("tesco express"), "Food & Drink")

    def test_keyword_anywhere_in_description(self):
        self.assertEqual(categorise("CARD PAYMENT TO SPOTIFY UK"), "Entertainment")

    def test_unknown_goes_to_other(self):
        self.assertEqual(categorise("MYSTERY SHOP LTD"), "Other")

    def test_netflix_is_not_transport(self):
        # "NETFLIX" contains the letters "TFL" - it must not be treated as Transport.
        self.assertEqual(categorise("NETFLIX.COM"), "Entertainment")

    def test_one_example_from_each_category(self):
        examples = {
            "SAINSBURYS SUPERMARKET": "Food & Drink",
            "PRET A MANGER": "Food & Drink",
            "TFL TRAVEL CHARGE": "Transport",
            "TRAINLINE": "Transport",
            "OCTOPUS ENERGY DD": "Bills",
            "NETFLIX.COM": "Entertainment",
            "CURRYS PC WORLD": "Shopping",
        }
        for description, expected in examples.items():
            with self.subTest(description=description):
                self.assertEqual(categorise(description), expected)

    def test_all_sample_spending_has_a_category(self):
        # Every payment in the sample file should match a keyword (none in "Other").
        for row in read_transactions("sample_transactions.csv"):
            if row["Amount"].startswith("-"):
                with self.subTest(description=row["Description"]):
                    self.assertNotEqual(categorise(row["Description"]), "Other")


class CategoryTotalsTest(unittest.TestCase):
    def test_adds_up_spending_per_category(self):
        rows = [
            make_row("TESCO STORES", "-10.00"),
            make_row("COSTA COFFEE", "-2.50"),
            make_row("UBER TRIP", "-7.25"),
        ]
        self.assertEqual(
            category_totals(rows),
            {"Food & Drink": Decimal("12.50"), "Transport": Decimal("7.25")},
        )

    def test_income_is_ignored(self):
        rows = [
            make_row("SALARY NORTHWIND LTD", "2350.00"),
            make_row("TESCO STORES", "-10.00"),
        ]
        self.assertEqual(category_totals(rows), {"Food & Drink": Decimal("10.00")})

    def test_money_adds_up_exactly(self):
        # With ordinary decimals (floats), 0.10 + 0.20 gives 0.30000000000000004.
        rows = [make_row("TESCO", "-0.10"), make_row("TESCO", "-0.20")]
        self.assertEqual(category_totals(rows)["Food & Drink"], Decimal("0.30"))

    def test_sample_file_totals(self):
        totals = category_totals(read_transactions("sample_transactions.csv"))
        self.assertEqual(
            totals,
            {
                "Shopping": Decimal("749.11"),
                "Food & Drink": Decimal("628.66"),
                "Transport": Decimal("463.05"),
                "Bills": Decimal("269.00"),
                "Entertainment": Decimal("45.96"),
            },
        )


class FormatTotalsTest(unittest.TestCase):
    def test_biggest_first_in_pounds(self):
        totals = {
            "Bills": Decimal("269.00"),
            "Shopping": Decimal("749.11"),
            "Entertainment": Decimal("45.96"),
        }
        self.assertEqual(
            format_totals(totals),
            [
                "Category        Amount",
                "-------------  -------",
                "Shopping       £749.11",
                "Bills          £269.00",
                "Entertainment  £ 45.96",
            ],
        )

    def test_thousands_get_a_comma(self):
        self.assertEqual(
            format_totals({"Bills": Decimal("1234.5")}),
            ["Category     Amount", "--------  ---------", "Bills     £1,234.50"],
        )


class FindUnusualTest(unittest.TestCase):
    def six_small_coffees(self):
        return [make_row("COSTA COFFEE", "-1.00") for _ in range(6)]

    def test_big_payment_is_flagged(self):
        big = make_row("WAGAMAMA", "-50.00")
        flagged = find_unusual(self.six_small_coffees() + [big])
        self.assertEqual(len(flagged), 1)
        row, category, average = flagged[0]
        self.assertEqual(row, big)
        self.assertEqual(category, "Food & Drink")
        self.assertEqual(average, Decimal("8.00"))  # (6 x £1 + £50) / 7

    def test_exactly_three_times_is_not_flagged(self):
        # Average is (6 x £1 + £4.50) / 7 = £1.50, and 3 x £1.50 = £4.50 exactly.
        rows = self.six_small_coffees() + [make_row("COSTA COFFEE", "-4.50")]
        self.assertEqual(find_unusual(rows), [])

    def test_just_over_three_times_is_flagged(self):
        rows = self.six_small_coffees() + [make_row("COSTA COFFEE", "-4.51")]
        self.assertEqual(len(find_unusual(rows)), 1)

    def test_categories_are_compared_separately(self):
        # £50 is huge for Food & Drink, but normal for Bills, so only the coffees count.
        rows = self.six_small_coffees() + [
            make_row("OCTOPUS ENERGY DD", "-50.00"),
            make_row("OCTOPUS ENERGY DD", "-50.00"),
        ]
        self.assertEqual(find_unusual(rows), [])

    def test_income_is_never_flagged(self):
        rows = self.six_small_coffees() + [make_row("SALARY NORTHWIND LTD", "2350.00")]
        self.assertEqual(find_unusual(rows), [])

    def test_sample_file_flags_exactly_two(self):
        flagged = find_unusual(read_transactions("sample_transactions.csv"))
        found = [(row["Description"], row["Amount"]) for row, _, _ in flagged]
        self.assertEqual(
            found,
            [("CURRYS PC WORLD", "-649.00"), ("TRAINLINE", "-312.40")],
        )


class FormatUnusualTest(unittest.TestCase):
    def test_line_shows_date_shop_amount_and_average(self):
        row = {"Date": "21/10/2026", "Description": "CURRYS PC WORLD", "Amount": "-649.00"}
        flagged = [(row, "Shopping", Decimal("749.11") / 6)]
        self.assertEqual(
            format_unusual(flagged),
            [
                "Date        Description       Amount  Category  Category average",
                "----------  ---------------  -------  --------  ----------------",
                "21/10/2026  CURRYS PC WORLD  £649.00  Shopping           £124.85",
            ],
        )

    def test_nothing_flagged(self):
        self.assertEqual(format_unusual([]), ["None found."])


if __name__ == "__main__":
    unittest.main()
