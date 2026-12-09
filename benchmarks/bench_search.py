import csv
import statistics
import time

from resale_grader.data import loadListings
from resale_grader.hashmap import HashMap
from resale_grader.search import AttributeIndex, searchLinear


# args - positional args
# kwargs - keyword args
# measures execution time of function over 5 runs
def measureTime(function, *args, **kwargs):
    times = []

    for i in range(5):
        start = time.perf_counter()
        function(*args, **kwargs)
        end = time.perf_counter()
        times.append(end - start)

    return statistics.median(times)


# creates a fresh index for each benchmark repetition
def buildIndex(listings, mapUsed):
    index = AttributeIndex(mapUsed=mapUsed)
    index.build(listings)

    return index


def benchmarkSearch():
    datasets = ["data/subset_10k.tsv", "data/subset_100k.tsv"]

    queries = [
        {"brand": "Nike"},
        {"category": "Men/Shoes"},
        {"condition": 1},
        {"minPrice": 20, "maxPrice": 50},
        {"brand": "Nike", "maxPrice": 50},
        {"brand": "Nike", "category": "Men/Shoes"},
    ]

    # query = {"brand": "Nike", "maxPrice": 50}
    # index.search(**query)
    # is the same as
    # index.search(brand="Nike", maxPrice=50)
    for dataPath in datasets:
        print(f"Loading {dataPath}", flush=True)

        listings = loadListings(dataPath)

        # measure build time seperatly once hash is built retreival is O(n) but building the index has cost
        customBuildTime = measureTime(buildIndex, listings, HashMap)
        dictBuildTime = measureTime(buildIndex, listings, dict)

        print(f"Custom attribute index build time: {customBuildTime:.6f}s")
        print(f"Dict build time: {dictBuildTime:.6f}s")

        print("Building index...", flush=True)
        index = AttributeIndex()
        index.build(listings)

        # Build with other functions for comparisoon
        dictIndex = AttributeIndex(mapUsed=dict)
        dictIndex.build(listings)

        print("Index Built Successfully", flush=True)

        print(f"\nDataset size: {len(listings)}")

        for query in queries:
            # verify both search methods return the same results
            indexedResults = index.search(**query)
            linearResults = searchLinear(listings, **query)
            dictResults = dictIndex.search(**query)

            assert indexedResults == dictResults
            assert indexedResults == linearResults

            # measure execution time of both search methods
            indexedTime = measureTime(index.search, **query)
            linearTime = measureTime(searchLinear, listings, **query)
            dictTime = measureTime(dictIndex.search, **query)

            # calculate how many times faster indexed search is
            speedup = linearTime / indexedTime
            dictSpeedup = indexedTime / dictTime

            print(f"\nQuery: {query}")
            print(f"Matches: {len(indexedResults)}")
            print(f"Indexed time: {indexedTime:.6f}s")
            print(f"Linear time: {linearTime:.6f}s")
            print(f"Python dict time: {dictTime:.6f}s")
            print(f"Speedup | Indexed vs linear : {speedup:.2f}x")
            print(f"Speedup | dict vs AttributeIndex: {dictSpeedup:.2f}x")


if __name__ == "__main__":
    benchmarkSearch()
