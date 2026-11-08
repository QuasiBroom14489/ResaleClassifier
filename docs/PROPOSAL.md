# Resale Listing Grader — Final Project Proposal
CSE 20312 Data Structures · Zane Johnson · Fall 2026

## Title & domain goal
**Resale Listing Grader.** You give it a used-item listing: title, brand, category, condition, asking price and shipping. It finds comparable items in a dataset of resale listings and reports:
- an estimated resale price: the median of the comparable items, with a 25th–75th percentile range
- expected profit and margin after platform fees and shipping
- a letter grade from **A to F** based on margin: A ≥ 40%, B 25–40%, C 10–25%, D 0–10%, F < 0%

**Data:** Kaggle *Mercari Price Suggestion Challenge* (`train.tsv`, ~1.48M rows: name, brand, category path, condition, price, shipping). Listings are typed in or loaded from a CSV. **No scraping**, because the marketplaces forbid it in their terms of service. Mercari prices are *asking* prices, not confirmed sales, so they stand in for real resale value. The write-up will say this.

## Relevant zyBook chapters & course topics
- **Hash tables:** open addressing, linear probing, load factor, resizing (HW06 word-count hash table). Ch. __
- **Heaps & priority queues:** sift-up/sift-down, heapify, `heapq` (lectures 11/4–11/6). Ch. __
- **Trees:** n-ary tree, parent pointers, traversal. Ch. __
- **Sorting & searching:** sorted arrays, binary search for percentiles
- **Algorithm analysis:** Big-O plus measured benchmarks

## Scope
**Core (must-have, ~10 h)**
- Custom hash map (bootstrap) → inverted index → top-k comparable items → median price estimate → A–F grade
- Benchmarks: linear scan vs. index lookup; my hash map vs. `dict`
- `unittest` tests for all of the above

**Add-ons (only if time allows)**
- My own bounded heap instead of `heapq`, benchmarked against a full sort
- Category-tree fallback when there are fewer than 5 comparable items
- Resale likelihood: the share of comparable items listed at or above a target price
- Benchmark at the full 1M+ rows

## Core data structures & libraries
| Structure | Role | Built by me? |
|---|---|---|
| **Hash map (open addressing, linear probing)** | Stores the inverted index (word → listing IDs) | **Yes (bootstrap)** |
| **Inverted index** | Finds candidate comparables without scanning all N rows | Yes |
| **Bounded min-heap (size k)** | Keeps the top-k most similar items in O(M log k) instead of O(M log M) | `heapq` in core; my own as an add-on |
| **N-ary category tree** | Falls back to a broader category when there are too few comparable items | Add-on |
| Sorted list + `bisect` | Price percentiles | Library |

Libraries: `pandas` (loading only), `bisect`, `heapq`, `matplotlib` (plots), `unittest`.

## Bootstrap sub-project
My own hash map in Python: open addressing with **linear probing**, the **djb2** string hash, **resizing by doubling when the load factor passes 0.7**, and tombstone deletes. The inverted index is built on it and handles common words with a stopword list plus a cap on ID-list length. Then I swap in Python's `dict` and compare build time, lookup time and memory, and explain the difference.

## Timeline (~14 h)
| Week of | Milestone | Hours |
|---|---|---|
| Nov 9 | Load the data and take a 100K-row subset; tokenizer; repo skeleton | 1.5 |
| Nov 9 | **Bootstrap:** custom hash map + tests (collisions, resize, delete) | 3 |
| Nov 16 | Inverted index + candidate retrieval + common-word cap | 2 |
| Nov 16 | Top-k by Jaccard similarity (`heapq`) + brand/category filter | 1.5 |
| Nov 30 | Median/percentile pricing, fees, margin, grade, CLI | 2 |
| Nov 30 | Benchmarks + plots | 2 |
| Dec 7 | Write-up + oral exam prep | 2 |

**Cut order if behind:** skip the add-ons → benchmark only at 10K/100K rows → simplify the CLI to grading from a CSV.

## Testing & performance analysis
**`unittest`:**
- Hash map: insert/get/update, forced collisions, resize keeps every key, tombstone delete, load-factor invariant
- Inverted index: correct IDs per word, stopword and cap behavior
- Top-k: matches `sorted(...)[:k]` on random data
- Grader: margin → grade boundaries, plus known listings with hand-checked results

**Benchmarks** at N = 10K / 100K (1M as a stretch):
1. Finding comparable items: **linear scan O(N)** vs. **index lookup O(Σ ID-list length)**
2. My hash map vs. `dict`: build time, lookup time, memory
3. Top-k: **bounded heap O(M log k)** vs. **full sort O(M log M)** as M grows

**Big-O note for the oral exam:** a hash lookup is O(1) on average *per word*. Gathering candidates still costs the total length of the matched ID lists, which is why the common-word cap matters.

## Risks
- Asking prices ≠ sale prices → the grade estimates resale value; it doesn't predict it. The write-up says so.
- Messy titles → normalize words and lean on the brand/category filters.
- Pure-Python memory and speed at 1M rows → develop at 100K; 1M is a stretch goal.
