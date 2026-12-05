import unittest

from processing.preprocessing import is_expensive, needs_warm_clothes


class PreprocessingTests(unittest.TestCase):
    def test_warm_clothes(self):
        self.assertTrue(needs_warm_clothes(-0.1))
        self.assertFalse(needs_warm_clothes(0))

    def test_expensive_rate(self):
        self.assertTrue(is_expensive(100.01))
        self.assertFalse(is_expensive(100))
