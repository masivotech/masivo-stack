import unittest
from shop import order_total, refund


class Shop(unittest.TestCase):
    def test_total(self):
        self.assertEqual(order_total([(1000, 2)]), 2000)

    def test_coupon(self):
        self.assertEqual(order_total([(1000, 2)], {"percent": 10}), 1800)

    def test_refund(self):
        self.assertEqual(refund(2000, 500), 500)


if __name__ == "__main__":
    unittest.main()
