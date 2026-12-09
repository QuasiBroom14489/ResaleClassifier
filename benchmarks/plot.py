# pandas allows us to read and group benchmark results
import pandas as pd

# matplotlib allows us to create graphs
import matplotlib.pyplot as plt

# ast allows us to convert the query strings in the csv
# back into python dictionaries
import ast

# os allows us to create the directory where graphs are saved
import os


# save the current graph and close it before creating another
def saveGraph(name):
    plt.tight_layout()
    plt.savefig(f"benchmarks/results/figures/{name}.png", dpi=300)
    plt.close()


# compare median search times for all three implementations
def plotSearchTimes(results):
    times = results.groupby("datasetSize")[
        ["linearTime", "customTime", "dictTime"]
    ].median()

    times.columns = ["Linear", "Custom HashMap", "Python dict"]

    # convert seconds into milliseconds
    times = times * 1000

    times.plot(kind="bar", figsize=(10, 6))

    # log scale allows us to compare very different execution times
    plt.yscale("log")
    plt.title("Median Search Execution Time")
    plt.xlabel("Dataset Size")
    plt.ylabel("Execution Time (ms, log scale)")
    plt.xticks(rotation=0)
    plt.legend()

    saveGraph("search_times")


# show how search performance changes as dataset size increases
def plotScaling(results):
    times = results.groupby("datasetSize")[
        ["linearTime", "customTime", "dictTime"]
    ].median()

    times = times * 1000

    plt.figure(figsize=(10, 6))

    plt.plot(
        times.index, times["linearTime"],
        marker="o", label="Linear"
    )

    plt.plot(
        times.index, times["customTime"],
        marker="o", label="Custom HashMap"
    )

    plt.plot(
        times.index, times["dictTime"],
        marker="o", label="Python dict"
    )

    plt.yscale("log")
    plt.title("Search Performance by Dataset Size")
    plt.xlabel("Number of Listings")
    plt.ylabel("Execution Time (ms, log scale)")
    plt.legend()
    plt.grid(alpha=0.3)

    saveGraph("search_scaling")


# determine which type of filter was used for each query
def getQueryType(query):
    query = ast.literal_eval(query)

    if len(query) == 1:
        if "brand" in query:
            return "Brand"

        if "category" in query:
            return "Category"

        if "condition" in query:
            return "Condition"

    if set(query.keys()).issubset({"minPrice", "maxPrice"}):
        return "Price Range"

    return "Combined"


# compare speedup for different types of search queries
def plotSpeedup(results):
    results = results.copy()

    # apply getQueryType to every query in the dataframe
    results["queryType"] = results["query"].apply(getQueryType)

    speedups = results.groupby(
        ["queryType", "datasetSize"]
    )["speedup"].median().unstack()

    speedups.plot(kind="bar", figsize=(10, 6))

    plt.yscale("log")
    plt.title("Indexed Search Speedup by Query Type")
    plt.xlabel("Query Type")
    plt.ylabel("Speedup vs Linear Search (log scale)")
    plt.xticks(rotation=0)
    plt.legend(title="Dataset Size")

    saveGraph("query_speedup")


# compare the upfront cost of constructing each index
def plotBuildTimes(results):
    times = results.groupby("datasetSize")[
        ["customBuildTime", "dictBuildTime"]
    ].first()

    times.columns = ["Custom HashMap", "Python dict"]

    times.plot(kind="bar", figsize=(10, 6))

    plt.title("Attribute Index Construction Time")
    plt.xlabel("Dataset Size")
    plt.ylabel("Construction Time (seconds)")
    plt.xticks(rotation=0)
    plt.legend()

    saveGraph("index_build_times")


def plotBenchmarks():
    results = pd.read_csv("benchmarks/results/search_results.csv")

    # create the output directory if it does not already exist
    os.makedirs("benchmarks/results/figures", exist_ok=True)

    plotSearchTimes(results)
    plotScaling(results)
    plotSpeedup(results)
    plotBuildTimes(results)

    print("All benchmark graphs generated successfully")


if __name__ == "__main__":
    plotBenchmarks()
