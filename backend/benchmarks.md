# TaskFlow — Algorithm Benchmark Results

Counted comparisons from the Section 2 counting wrappers (insertion_sort_count, binary_search_count, linear_search_count), run against real rows seeded by seed.py.

### Size = 10 tasks

- insertion_sort_count (random order):            19 comparisons
- insertion_sort_count (already sorted, best case):          9 comparisons
- insertion_sort_count (reverse sorted, worst case):         34 comparisons
- binary_search_count (present):  index=5      comparisons=3
- binary_search_count (absent):   index=-1     comparisons=4
- linear_search_count (present):  index=2      comparisons=3
- linear_search_count (absent):   index=-1     comparisons=10

### Size = 500 tasks

- insertion_sort_count (random order):         39447 comparisons
- insertion_sort_count (already sorted, best case):        499 comparisons
- insertion_sort_count (reverse sorted, worst case):      83676 comparisons
- binary_search_count (present):  index=250    comparisons=8
- binary_search_count (absent):   index=-1     comparisons=9
- linear_search_count (present):  index=142    comparisons=143
- linear_search_count (absent):   index=-1     comparisons=500

### Size = 3000 tasks

- insertion_sort_count (random order):       1494790 comparisons
- insertion_sort_count (already sorted, best case):       2999 comparisons
- insertion_sort_count (reverse sorted, worst case):    3001860 comparisons
- binary_search_count (present):  index=1500   comparisons=11
- binary_search_count (absent):   index=-1     comparisons=12
- linear_search_count (present):  index=1634   comparisons=1635
- linear_search_count (absent):   index=-1     comparisons=3000