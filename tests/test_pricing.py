import unittest

from resale_grader.pricing import median, percentile

prices = [10, 20, 30, 40]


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

    def testPercentile25(self):
        self.assertEqual(percentile(prices, 0.25), 17.5)

    def testPercentile50(self):
        self.assertEqual(percentile(prices, 0.50), 25)

    def testPercentile75(self):
        self.assertEqual(percentile(prices, 0.75), 32.5)

    def testPercentileMin(self):
        self.assertEqual(percentile(prices, 0), 10)

    def testPercentileMax(self):
        self.assertEqual(percentile(prices, 1), 40)

    def testPercentileEmpty(self):
        self.assertIsNone(percentile([], 0.25))

    def testPercentileSingle(self):
        self.assertEqual(percentile([15], 0.75), 15)
