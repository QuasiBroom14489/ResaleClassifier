import unittest

from resale_grader.pricing import median


class TestPricingMethods(unittest.TestCase):
    def testMedianOdd(self):
        self.assertEqual(median([10, 20, 30]), 20)

    def testMedianEven(self):
        self.assertEqual(median([10, 20, 30, 30]), 25)

    def testUnordered(self):
        self.assertEqual(median([30, 10, 40, 90, 60, 80, 1]), 40)

    def testMedianEmpty(self):
        self.assertIsNone(median([]))

    def testMedianSingle(self):
        self.assertEqual(median([10]), 10)
