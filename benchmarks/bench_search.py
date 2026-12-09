import csv
import statistics
import time

from resale_grader.data import loadListings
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


if __name__ == "__main__":
    print(measureTime(time.sleep, 0.1))
