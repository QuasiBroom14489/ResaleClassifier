import unittest
from resale_grader.data import loadListings

class TestDataLoader(unittest.TestCase):
    def test_sample_size(self):
        df = loadListings("data/train.tsv", 10)
        self.assertEqual(len(df), 10)