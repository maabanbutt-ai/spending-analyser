import unittest

from spending import categorise, read_transactions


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


if __name__ == "__main__":
    unittest.main()
