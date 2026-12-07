import unittest

from spending import read_transactions


class ReadTransactionsTest(unittest.TestCase):
    def test_sample_file_has_60_transactions(self):
        transactions = read_transactions("sample_transactions.csv")
        self.assertEqual(len(transactions), 60)


if __name__ == "__main__":
    unittest.main()
