import unittest

import tools


class ToolTests(unittest.TestCase):
    def test_get_time_returns_readable_time(self):
        self.assertTrue(tools.get_time().startswith("It's "))

    def test_get_date_returns_readable_date(self):
        self.assertTrue(tools.get_date().startswith("Today is "))

    def test_calculate_arithmetic_expression(self):
        self.assertEqual(tools.calculate("128 * 46 + 12"), "5,900")

    def test_calculate_supports_power(self):
        self.assertEqual(tools.calculate("2^3"), "8")

    def test_calculate_rejects_non_arithmetic_input(self):
        self.assertIsNone(tools.calculate("__import__('os').getcwd()"))


if __name__ == "__main__":
    unittest.main()
