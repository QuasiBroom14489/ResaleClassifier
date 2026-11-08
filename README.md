# Resale Classifier

Grades used-item resale listings (A–F) by finding comparable items in the Mercari
dataset and estimating resale price and profit margin.

Final project for **CSE 20312 Data Structures** (Notre Dame, Fall 2026).

## Data structures
- **Custom hash map** (open addressing, linear probing, djb2, resize at α > 0.7) — the bootstrap sub-project, benchmarked against `dict`
- **Inverted index** (word → listing IDs) for finding comparable items without scanning every row
- **Bounded heap** for top-k most similar comparable items (`heapq` in core; custom as an add-on)
- **Category tree** fallback (add-on)

## Layout
```
src/resale_grader/   implementation
tests/               unittest suites
benchmarks/          timing scripts and plots
data/                dataset (not committed — see data/README.md)
docs/PROPOSAL.md     project proposal
```

## Run tests
```
python3 -m unittest discover -s tests
```
