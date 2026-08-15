"""
algorithms.py
-------------
Hand-rolled sorting and searching used by two real endpoints on the
Section 1 backend (main.py): GET /tasks?sort=... and GET /tasks/search.

Two families of functions live here:
  1. The "plain" functions (insertion_sort, binary_search, linear_search)
     that the live endpoints actually call.
  2. The "counting" wrapper functions (insertion_sort_count,
     binary_search_count, linear_search_count) that reimplement the
     exact same logic but also count comparisons, used only by the
     benchmark script (benchmark.py) -- never by the live endpoints.

Never uses Python's built-in sorted()/list.sort() anywhere in this file.
"""


# ---------------------------------------------------------------------
# 1. Plain functions -- what the live endpoints call
# ---------------------------------------------------------------------
def insertion_sort(records, key):
    """
    Sorts `records` (a list of dicts) in place, ascending by
    record[key], using the standard insertion-sort structure.
    Mutates the list directly; no return value.
    """
    for i in range(1, len(records)):
        current = records[i]
        current_val = current[key]
        j = i - 1
        while j >= 0 and records[j][key] > current_val:
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current


def binary_search(sorted_records, target_value, key):
    """
    Standard low/high/mid binary search over a list already sorted
    ascending by record[key]. Returns the index of a record whose
    record[key] == target_value, or -1 if no such record exists.
    """
    low, high = 0, len(sorted_records) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        if mid_val == target_value:
            return mid
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def linear_search(records, target_value, key):
    """
    Baseline scan: returns the index of the first record whose
    record[key] == target_value, or -1 if absent.
    """
    for i, record in enumerate(records):
        if record[key] == target_value:
            return i
    return -1


# ---------------------------------------------------------------------
# 2. Counting wrapper functions -- used only by benchmark.py
# ---------------------------------------------------------------------
def insertion_sort_count(records, key):
    """
    Sorts `records` in place exactly as insertion_sort does, and
    returns a single integer: the number of key comparisons performed.
    """
    comparisons = 0
    for i in range(1, len(records)):
        current = records[i]
        current_val = current[key]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if records[j][key] > current_val:
                records[j + 1] = records[j]
                j -= 1
            else:
                break
        records[j + 1] = current
    return comparisons


def binary_search_count(sorted_records, target_value, key):
    """
    Same logic as binary_search, but returns
    {"index": ..., "comparison_count": ...}.
    """
    comparisons = 0
    low, high = 0, len(sorted_records) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        comparisons += 1
        if mid_val == target_value:
            return {"index": mid, "comparison_count": comparisons}
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
    return {"index": -1, "comparison_count": comparisons}


def linear_search_count(records, target_value, key):
    """
    Same logic as linear_search, but returns
    {"index": ..., "comparison_count": ...}.
    comparison_count counts one comparison per record inspected, so
    for an absent value it equals len(records).
    """
    comparisons = 0
    for i, record in enumerate(records):
        comparisons += 1
        if record[key] == target_value:
            return {"index": i, "comparison_count": comparisons}
    return {"index": -1, "comparison_count": comparisons}

