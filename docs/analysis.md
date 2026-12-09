# Data Structure and Performance Analysis

Zane Johnson | CSE 20312 Data Structures | Fall 2026

## 1. Design goal

The main question I wanted to answer was whether building an attribute index on resale listings would improve repeated searches compared to scanning the entire dataset every time. I also wanted to compare the same indexing algorithm using my own hash map and Python's built-in dictionary. The project focuses on search rather than the full grading system from my original proposal.

## 2. Custom hash map

The bootstrap component is a custom hash map implemented in Python using open addressing and linear probing. When a key hashes to an occupied position, the map checks the following positions until it finds the key or an available slot, wrapping around the table as necessary.

Linear probing is simple and has good locality, but it can cause primary clustering. Groups of occupied slots can grow as new keys collide with them, increasing the number of probes required. Resizing the table as it fills helps keep probing costs manageable. The design uses a target load factor of 0.7 and doubles the capacity when resizing.

Deletion uses tombstones rather than simply marking a slot empty. Clearing a slot would break a probe chain and could cause a lookup to stop before reaching a key that was inserted after a collision. A tombstone preserves the chain while allowing the position to be reused later.

Under a reasonable hash distribution and controlled load factor, lookup and deletion are expected O(1), and insertion is expected amortized O(1). A lookup can degrade to O(u) in the worst case, where u is the number of stored keys, assuming capacity is proportional to u. Resizing requires reinserting existing entries; this is expected O(u) under the same hashing assumptions. Severe collisions can make reinsertion more expensive.

CPython's dict is implemented in optimized C and uses an open-addressed table with a perturbation-based probe sequence rather than simple linear probing. It has similar expected asymptotic operation costs, but different constant factors, memory layout, and collision behavior. The experiment compares the complete attribute indexes, not isolated map operations.

## 3. Attribute index

Each attribute map associates a normalized attribute value with a list of listing IDs. For example, the brand map might store `nike -> [0, 4, 12]`.

The category index stores every prefix of a category path. A listing in `Men/Shoes/Sneakers` is indexed under `men`, `men/shoes`, and `men/shoes/sneakers`. This allows a search at a broader category level without scanning all category strings. The tradeoff is extra storage for the additional posting lists.

Brand and category strings are stripped and converted to lowercase. Empty brands are not indexed. Condition IDs are used directly as keys.

For a query with multiple filters, the search retrieves the relevant ID lists and sorts them by length. It converts the smallest list into a set, intersects it with the remaining lists, and returns sorted matching IDs. Starting with the smallest list limits the size of the intermediate result. It does not eliminate the cost of examining the other candidate lists, which are passed to `intersection_update` as iterables.

## 4. Price range and statistics

During index construction, the program creates a sorted list of `(price, listingID)` tuples. `bisect_left` and `bisect_right` locate the boundaries of an inclusive price range. Finding these boundaries takes O(log N), while retrieving the r IDs inside the range takes O(r). The price IDs can then be intersected with the other attribute filters.

The pricing functions calculate the median and percentiles using sorted prices and linear interpolation. For a percentile p between 0 and 1, the position is `p * (k - 1)`, where k is the number of prices. The fractional part of that position determines the weight between neighboring values.

`priceStats()` sorts the price list once and passes the presorted list to its helper functions. Minimum and maximum can be read directly from the first and last elements. The CLI calculates statistics over all matches, sorts listings by price for display, and applies the result limit only to the displayed listings.

## 5. Complexity

Let N be the number of listings, u the number of distinct map keys, d the maximum category depth, S the sum of the lengths of all retrieved candidate lists (including any price-range list), r the number of IDs inside a requested price range, and k the number of final matches. The table assumes bounded attribute string lengths and expected hash-table behavior unless otherwise stated.

| Operation | Time complexity | Explanation |
| --- | --- | --- |
| Hash map lookup / deletion | Expected O(1), worst O(u) | Probing depends on collisions |
| Hash map insertion | Expected amortized O(1) | Occasional resize and reinsertion |
| Hash map resize | Expected O(u) | Reinsert live entries |
| Linear search | O(N) | Examines each listing once; IDs are already in ascending order in the prepared datasets |
| Build attribute maps | Expected O(Nd) | Store brand, condition, and category prefixes |
| Sort price index | O(N log N) worst case | Sort all price/ID pairs |
| Complete index construction | Expected O(Nd + N log N) | Attribute indexing plus price sorting |
| Price range retrieval | O(log N + r) | Binary search plus materializing matching IDs |
| Indexed query | Expected O(S + k log k), plus O(log N) when using a price filter | Retrieve postings, intersect, sort final IDs |
| Median / percentile on unsorted prices | O(k log k) worst case | Sorting dominates |
| Median / percentile on presorted prices | O(1) | Direct indexing and arithmetic |
| Complete price statistics | O(k log k) worst case | Sort once, then compute statistics |

The attribute index requires O(Nd) additional storage for posting lists and the sorted price array, assuming bounded key lengths. If category depth is bounded, this is O(N). Search result storage depends on the number of candidates and matches. Price statistics use O(k) additional space for a sorted copy.

The indexed search is not an O(1) algorithm just because it uses hash maps. Broad filters may retrieve a large fraction of the dataset, and sorting the final results adds work. In contrast, a selective brand query can avoid examining most listings.

## 6. Benchmark methodology

Three implementations were compared:

1. `searchLinear()`: row-by-row traversal using pandas `iterrows()`.
2. `AttributeIndex()` using the custom HashMap.
3. `AttributeIndex(mapUsed=dict)` using Python's built-in dictionary.

The tests used 10,000 and 100,000 listing subsets from the Mercari training dataset. The same workload of 50 generated queries was used on both datasets, with a fixed random seed of 42. There were ten queries in each group: brand, category, condition, price range, and brand combined with a maximum price. Some generated queries repeat.

Before timing each query, the benchmark checks that all three implementations return identical listing IDs. Each search is timed five times with `time.perf_counter()` and the median is recorded. Index construction is measured separately, using a fresh index for each repetition. Dataset loading is outside the timed search operations. The reported query times exclude price statistics and CLI display.

The resulting CSV contains 100 query records. The summary search times are medians across the per-query median runtimes. Speedups are calculated individually for each query before taking their median.

## 7. Results

### Search execution time

| Implementation | 10K (ms) | 100K (ms) |
| --- | ---: | ---: |
| Linear | 121.080 | 1,212.705 |
| Custom index | 0.057 | 0.747 |
| Dict index | 0.061 | 0.866 |

![Median search times](../benchmarks/results/figures/search_times.png)

The median speedup of the custom index over the linear baseline was 2,137.18x at 10K listings and 1,648.43x at 100K. These are medians of per-query speedups, not ratios of the aggregate median times.

Both indexes had similar query performance. The custom index had slightly lower aggregate median times, but this does not show that individual custom hash map lookups are faster than dict. Set intersection, list processing, sorting, and timing variability can all affect the results.

### Dataset scaling

![Search scaling](../benchmarks/results/figures/search_scaling.png)

When the dataset increased by a factor of ten, linear search time increased by about 10.02x. Custom indexed search increased by about 13.1x, and dict indexed search increased by about 14.2x, using the rounded reported times. The linear result is consistent with O(N). The indexed runtimes also grow because larger datasets can have larger candidate lists. The indexes remain substantially faster in absolute query time for this workload. Two dataset sizes are not enough to establish an asymptotic growth rate experimentally.

### Query type

![Speedup by query type](../benchmarks/results/figures/query_speedup.png)

Brand queries showed the largest median speedup. Price-range and combined queries had smaller speedups because retrieving IDs from the sorted price array and intersecting candidate lists adds work. The linear baseline also benefits from early rejection in combined queries. The performance advantage depends on the filters and their selectivity.

### Construction time

| Implementation | 10K (s) | 100K (s) |
| --- | ---: | ---: |
| Custom index | 0.278115 | 2.762827 |
| Dict index | 0.166157 | 1.679665 |

![Index construction times](../benchmarks/results/figures/index_build_times.png)

The custom index took about 1.67x as long to construct at 10K and 1.64x at 100K. This is consistent with the expected overhead of implementing probing and insertion in Python rather than using CPython's optimized dictionary. Both construction times grew by approximately ten times over the tested dataset sizes. This observation does not eliminate the worst-case sorting term in the theoretical analysis.

The index introduces an upfront cost. It is most useful when the same dataset is searched repeatedly, because the construction cost is paid once and then shared across subsequent queries. A single CLI invocation builds an index anew, so the search-only speedup should not be interpreted as the end-to-end speedup of that invocation.

## 8. Testing and limitations

The test suite covers dataset loading, hash map insertion and lookup, collisions, resizing and deletion, tombstone reuse, attribute filtering, category prefixes, price boundaries, statistics, comparison with linear search, and command-line integration. Small controlled datasets make expected results easier to verify. The full benchmark also checks equivalent outputs on real data.

Limitations:

- The linear baseline uses `iterrows()`, which has substantial Python overhead. Optimized vectorized pandas filtering was not benchmarked.
- The experiment uses two dataset sizes and a fixed workload; the results should not be generalized to every possible dataset or query distribution.
- Standalone hash map operation timings, memory consumption, and probe counts were not measured. Their discussion is theoretical.
- Very short query timings are sensitive to noise, and the experiment does not report uncertainty intervals.
- Price statistics describe recorded dataset prices, not guaranteed resale values or future profits.

## 9. Conclusion

The main benefit came from the attribute index rather than replacing Python's dictionary. Both indexed implementations significantly reduced repeated query time compared with the row-by-row baseline. Building the custom hash map helped me understand collision resolution, load factor, resizing, and deletion, while the attribute index showed how those concepts can be applied to a practical search problem. The resulting package provides a reusable foundation for future comparable-listing and resale analysis tools.

