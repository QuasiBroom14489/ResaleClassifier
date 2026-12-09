# Data

Not committed. Download the Kaggle **Mercari Price Suggestion Challenge** dataset
(https://www.kaggle.com/c/mercari-price-suggestion-challenge/data) and place
`train.tsv` in this folder.

Development uses a 100K-row subset; the full ~1.48M rows are for benchmarks only.


# ResaleClassifier

Zane Johnson | CSE 20312 Data Structures | University of Notre Dame | Fall 2026

ResaleClassifier is a Python command-line tool for searching used-item listings and analyzing their prices. The goal of this project was to build an attribute index using my own hash map and compare its performance with a linear search and an index using Python's built-in dictionary.

The original proposal included a full resale grading system. After discussing the scope with my TA, I focused the final project on listing search and price statistics. This provides a foundation for a future resale grading application.

## Features

- Search by brand, hierarchical category, condition, and minimum or maximum price.
- Combine multiple filters in one search.
- Calculate count, median, 25th and 75th percentiles, minimum, and maximum for all matching listings.
- Display matching listings from cheapest to most expensive, with a configurable result limit.
- Compare the custom index against a linear scan and a dictionary-based index.

## Installation

Python 3.9 or newer is required.

```bash
git clone https://github.com/QuasiBroom14489/ResaleClassifier.git
cd ResaleClassifier
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The editable installation registers the `resale` command and makes the `resale_grader` package importable. Matplotlib is included in the optional development dependencies for generating benchmark graphs.

## Dataset

The project uses the training data from the [Mercari Price Suggestion Challenge](https://www.kaggle.com/competitions/mercari-price-suggestion-challenge/data). The benchmarks use 10,000 and 100,000 listing subsets.

The raw dataset is not included in the repository. Follow `data/README.md` and use `scripts/createSubsets.py` to prepare `data/subset_10k.tsv` and `data/subset_100k.tsv` before running searches and benchmarks. The price statistics describe the prices recorded in the dataset, not guaranteed future resale prices.

## Usage

```bash
resale search --help
resale search --brand Nike --data data/subset_10k.tsv --limit 3
resale search --brand Nike --category "Men/Shoes" --condition 1 --min-price 20 --max-price 80 --limit 10
```

| Argument | Description |
| --- | --- |
| `--brand` | Brand name, case insensitive |
| `--category` | Category or category prefix |
| `--condition` | Condition ID from 1 to 5 |
| `--min-price` | Inclusive minimum price |
| `--max-price` | Inclusive maximum price |
| `--limit` | Maximum listings displayed (default 20) |
| `--data` | TSV path (default `data/subset_100k.tsv`) |

At least one search filter is required. The display limit does not change the statistics calculated over all matches.

Example statistics from a Nike search on the 10K dataset:

```text
Search Statistics
-------------------------
Count: 349
Median: $22.00
25th Percentile: $14.00
75th Percentile: $36.00
Minimum: $3.00
Maximum: $215.00
```

## Data structures

- **HashMap:** Custom open-addressed hash table using linear probing, resizing, and tombstones for deletion.
- **AttributeIndex:** Maps brand, category prefixes, and condition to lists of matching listing IDs. The underlying map can be switched between my HashMap and Python's dict.
- **Sorted price array:** Stores `(price, listingID)` pairs and uses binary search to find inclusive price ranges.
- **Sets:** Intersect candidate ID lists when multiple filters are provided, starting with the smallest list.
- **Pricing:** Sorts matching prices once to calculate median, percentiles, minimum, and maximum.

## Performance results

Each search was timed five times using `time.perf_counter()`. The same 50 generated queries were used on each dataset, and all three search methods were checked for identical results. Index construction was measured separately.

| Measurement | 10,000 listings | 100,000 listings |
| --- | ---: | ---: |
| Median linear search (ms) | 121.080 | 1,212.705 |
| Median custom indexed search (ms) | 0.057 | 0.747 |
| Median dict indexed search (ms) | 0.061 | 0.866 |
| Custom index construction (s) | 0.278115 | 2.762827 |
| Dict index construction (s) | 0.166157 | 1.679665 |
| Median custom index speedup over linear | 2,137.18x | 1,648.43x |

The custom attribute index was substantially faster than the row-by-row linear search baseline. Python's dictionary built the index faster, while both indexed implementations had similar query performance. These results exclude index construction from query time and do not establish that the custom hash map itself is faster than dict.

![Median search execution time](benchmarks/results/figures/search_times.png)

![Search performance by dataset size](benchmarks/results/figures/search_scaling.png)

![Indexed search speedup by query type](benchmarks/results/figures/query_speedup.png)

![Index construction time](benchmarks/results/figures/index_build_times.png)

See [the technical analysis](docs/analysis.md) for complexity, methodology, and limitations.

## Tests and benchmarks

Run from the repository root:

```bash
python -m unittest discover -s tests -v
python -u benchmarks/bench_search.py
python benchmarks/plot.py
```

The benchmark produces `benchmarks/results/search_results.csv`. The plotting script generates four PNGs in `benchmarks/results/figures/`.

## Repository layout

```text
src/resale_grader/
    data.py          Dataset loading
    hashmap.py       Custom hash map
    search.py        Attribute index and linear search
    pricing.py       Price statistics
    cli.py           Command-line interface
tests/               Automated unit and integration tests
benchmarks/          Timing scripts, CSV results, and graphs
scripts/             Dataset preparation
data/                Local dataset files and setup instructions
docs/                Technical analysis and AI disclosure
pyproject.toml       Package configuration
```

## Future work

The index can be reused by a separate application to find comparable listings and eventually estimate resale value, profit, and margins. Title similarity, automatic grading, and a graphical interface are outside the scope of this submission.

I used AI during development for explanation and documentation. 

