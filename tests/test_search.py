import re
import unittest

import pandas as pd

from resale_grader.search import AttributeIndex


class TestAttributeIndex(unittest.TestCase):
    # setup function for unittest allows us to know what expected output is rather than using entire set.
    def setUp(self):
        self.listings = pd.DataFrame(
            [
                {
                    "brand_name": "Nike",
                    "category_name": "Men/Shoes/Sneakers",
                    "item_condition_id": 1,
                },
                {
                    "brand_name": "Adidas",
                    "category_name": "Men/Shoes/Running",
                    "item_condition_id": 2,
                },
                {
                    "brand_name": "Nike",
                    "category_name": "Men/Shirts",
                    "item_condition_id": 1,
                },
                {
                    "brand_name": "",
                    "category_name": "Kids/Shoes",
                    "item_condition_id": 1,
                },
            ]
        )

        self.index = AttributeIndex()
        self.index.build(self.listings)

    def testBrandSearch(self):
        results = self.index.search(brand="Nike")
        self.assertEqual(results, [0, 2])

    def testCategoryPrefix(self):
        results = self.index.search(category="Men/Shoes")
        self.assertEqual(results, [0, 1])

    def testMultipleFilters(self):
        results = self.index.search(brand="Nike", category="Men/Shoes", condition=1)
        self.assertEqual(results, [0])

    def testUnknownBrand(self):
        results = self.index.search(brand="SuperTottttallyRealBrand")
        self.assertEqual(results, [])

    def testCaseSensitiity(self):
        results = self.index.search(brand="NIKE")
        self.assertEqual(results, [0, 2])

    def testCompareHashVsDict(self):
        dictIndex = AttributeIndex(mapUsed=dict)
        dictIndex.build(self.listings)

        customResults = self.index.search(
            brand="Nike", category="Men/Shoes", condition=1
        )
        dictResults = dictIndex.search(brand="Nike", category="Men/Shoes", condition=1)

        self.assertEqual(customResults, dictResults)

    def testEmptyBrand(self):
        results = self.index.search(category="Kids/shoes")
        self.assertEqual(results, [3])
