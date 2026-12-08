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

    def test_calculate_supports_multiplication_x(self):
        self.assertEqual(tools.calculate("12 x 4"), "48")

    def test_calculate_supports_unary_and_parentheses(self):
        self.assertEqual(tools.calculate("-(5 + 3) * 2"), "-16")

    def test_calculate_rejects_code_execution(self):
        self.assertIsNone(tools.calculate("__import__('os').getcwd()"))

    def test_calculate_rejects_resource_exhaustion(self):
        self.assertIsNone(tools.calculate("9 ** 999999999"))
        self.assertIsNone(tools.calculate("9 ** 11"))
        self.assertIsNone(tools.calculate("1" * 129))

    def test_calculate_rejects_unsupported_syntax(self):
        self.assertIsNone(tools.calculate("[1, 2, 3]"))
        self.assertIsNone(tools.calculate("1 / 0"))


if __name__ == "__main__":
    unittest.main()
