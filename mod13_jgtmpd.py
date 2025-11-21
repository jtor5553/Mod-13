import unittest
import re
from datetime import datetime

def validate_symbol(symbol: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{1,7}", symbol))

def validate_chart_type(chart_type: str) -> bool:
    return chart_type in ("1", "2")

def validate_time_series(time_series: str) -> bool:
    return time_series in ("1", "2", "3", "4")

def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

class TestInputValidation(unittest.TestCase):

    def test_symbol_valid(self):
        self.assertTrue(validate_symbol("AAPL"))
        self.assertTrue(validate_symbol("MSFT"))
        self.assertTrue(validate_symbol("T"))

    def test_symbol_invalid(self):
        self.assertFalse(validate_symbol("apple"))
        self.assertFalse(validate_symbol("AAPL123"))
        self.assertFalse(validate_symbol(""))
        self.assertFalse(validate_symbol("ABCDEFGH"))

    def test_chart_type_valid(self):
        self.assertTrue(validate_chart_type("1"))
        self.assertTrue(validate_chart_type("2"))

    def test_chart_type_invalid(self):
        self.assertFalse(validate_chart_type("0"))
        self.assertFalse(validate_chart_type("3"))
        self.assertFalse(validate_chart_type("a"))

    def test_time_series_valid(self):
        self.assertTrue(validate_time_series("1"))
        self.assertTrue(validate_time_series("2"))
        self.assertTrue(validate_time_series("3"))
        self.assertTrue(validate_time_series("4"))

    def test_time_series_invalid(self):
        self.assertFalse(validate_time_series("0"))
        self.assertFalse(validate_time_series("5"))
        self.assertFalse(validate_time_series("x"))

    def test_date_valid(self):
        self.assertTrue(validate_date("2024-01-30"))
        self.assertTrue(validate_date("1999-12-31"))

    def test_date_invalid(self):
        self.assertFalse(validate_date("2024-13-01"))
        self.assertFalse(validate_date("2024-02-30"))
        self.assertFalse(validate_date("01-01-2024"))
        self.assertFalse(validate_date("2024/01/01"))

if __name__ == "__main__":
    unittest.main()
