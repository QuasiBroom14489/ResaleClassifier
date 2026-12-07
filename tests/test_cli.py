# os allows us to interact with the operating system, file paths,
import os

# subprocess allows us to execute terminal commands from within python
import subprocess

# sys allows us to access the python interpreter that is running the tests
import sys
import tempfile
import unittest

import pandas as pd


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tempDir = tempfile.TemporaryDirectory()

        self.dataPath = os.path.join(self.tempDir.name, "test_listings.tsv")

        listings = pd.DataFrame(
            [
                {
                    "train_id": 0,
                    "name": "Nike Sneakers",
                    "brand_name": "Nike",
                    "category_name": "Men/Shoes/Sneakers",
                    "item_condition_id": 1,
                    "price": 90.0,
                    "shipping": 0,
                },
                {
                    "train_id": 1,
                    "name": "Adidas Running Shoes",
                    "brand_name": "Adidas",
                    "category_name": "Men/Shoes/Running",
                    "item_condition_id": 2,
                    "price": 40.0,
                    "shipping": 0,
                },
                {
                    "train_id": 2,
                    "name": "Nike Shirt",
                    "brand_name": "Nike",
                    "category_name": "Men/Shirts",
                    "item_condition_id": 1,
                    "price": 50.0,
                    "shipping": 1,
                },
            ]
        )

        # save dataframe as a tsv so loadListings can read it
        # index=False prevents pandas from adding an extra index column
        listings.to_csv(self.dataPath, sep="\t", index=False)

    # tearDown runs after each test and removes the temporary directory
    def tearDown(self):
        self.tempDir.cleanup()

    # *args allows the method to take any number of arguments
    def runCLI(self, *args):

        # copy the current environment variables
        env = os.environ.copy()
        env["PYTHONPATH"] = "src"

        return subprocess.run(
            [
                sys.executable,
                "-m",
                "resale_grader.cli",
                "search",
                "--data",
                self.dataPath,
                *args,
            ],
            capture_output=True,
            text=True,
            # use our modified environment variables
            env=env,
        )

    # returncode 0 means successful execution
    # returncode 2 means argparse rejected an argument
    def testHelp(self):
        result = self.runCLI("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--brand", result.stdout)
        self.assertIn("--category", result.stdout)
        self.assertIn("--limit", result.stdout)

    def testNoFilters(self):
        result = self.runCLI()

        self.assertEqual(result.returncode, 2)
        self.assertIn("filter", result.stderr)

    def testInvalidPriceRange(self):
        result = self.runCLI("--min-price", "100", "--max-price", "20")

        self.assertEqual(result.returncode, 2)

    def testNegativeMinPrice(self):
        result = self.runCLI("--min-price", "-10")

        self.assertEqual(result.returncode, 2)

    def testNegativeMaxPrice(self):
        result = self.runCLI("--max-price", "-10")

        self.assertEqual(result.returncode, 2)

    def testInvalidCondition(self):
        result = self.runCLI("--condition", "6")

        self.assertEqual(result.returncode, 2)

    def testInvalidLimit(self):
        result = self.runCLI("--brand", "Nike", "--limit", "0")

        self.assertEqual(result.returncode, 2)

    def testValidSearch(self):
        result = self.runCLI("--brand", "Nike")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Count: 2", result.stdout)
        self.assertIn("Median: $70.00", result.stdout)
        self.assertIn("25th Percentile: $60.00", result.stdout)
        self.assertIn("75th Percentile: $80.00", result.stdout)
        self.assertIn("Minimum: $50.00", result.stdout)
        self.assertIn("Maximum: $90.00", result.stdout)

    # limiting the number of displayed listings should not
    # change the statistics calculated from all matching listings
    def testResultLimit(self):
        result = self.runCLI("--brand", "Nike", "--limit", "1")

        self.assertEqual(result.returncode, 0)

        self.assertEqual(result.stdout.count("Name:"), 1)

        self.assertIn("Count: 2", result.stdout)

        # the cheaper listing should be displayed first
        self.assertIn("Name: Nike Shirt", result.stdout)

    def testNoMatches(self):
        result = self.runCLI("--brand", "UnknownBrand")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Count: 0", result.stdout)
        self.assertIn("Median: N/A", result.stdout)
        self.assertNotIn("Name:", result.stdout)


if __name__ == "__main__":
    unittest.main()
