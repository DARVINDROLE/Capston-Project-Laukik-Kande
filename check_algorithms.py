"""
check_algorithms.py
--------------------
Automated checks for the Section 2 algorithms, using plain if/else
statements (no assert, pytest, or unittest) that print a PASS/FAIL
line per case and always complete without raising.

Run with:
    python3 check_algorithms.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.algorithms import (
    insertion_sort,
    binary_search,
    linear_search,
    insertion_sort_count,
    binary_search_count,
    linear_search_count,
)


def check(case_name, result, expected):
    if result == expected:
        print(f"PASS: {case_name}")
    else:
        print(f"FAIL: {case_name} — expected {expected}, got {result}")


def main():
    # 1. insertion_sort on an empty list leaves it empty, no error.
    empty = []
    try:
        insertion_sort(empty, "val")
        check("insertion_sort empty list stays empty", empty, [])
    except Exception as e:
        print(f"FAIL: insertion_sort empty list stays empty — raised {e!r}")

    # 2. insertion_sort on a single-element list leaves it unchanged.
    single = [{"val": 42}]
    try:
        insertion_sort(single, "val")
        check("insertion_sort single-element list unchanged", single, [{"val": 42}])
    except Exception as e:
        print(f"FAIL: insertion_sort single-element list unchanged — raised {e!r}")

    # 3. binary_search finds a value at the first, last, and middle index
    #    of a sorted list of distinct key values.
    sorted_list = [{"val": v} for v in [10, 20, 30, 40, 50]]
    check("binary_search finds first index", binary_search(sorted_list, 10, "val"), 0)
    check("binary_search finds last index", binary_search(sorted_list, 50, "val"), 4)
    check("binary_search finds middle index", binary_search(sorted_list, 30, "val"), 2)

    # 4. binary_search returns the not-found result (-1) when absent.
    check("binary_search returns -1 when absent", binary_search(sorted_list, 999, "val"), -1)

    # 5. insertion_sort_count on a small hand-checkable list:
    #    (a) leaves the list correctly sorted
    #    (b) returns a plain int > 0 for a list with more than one element
    small = [{"val": 3}, {"val": 1}, {"val": 2}]
    count_result = insertion_sort_count(small, "val")
    check("insertion_sort_count sorts correctly", small, [{"val": 1}, {"val": 2}, {"val": 3}])
    is_positive_int = type(count_result) == int and count_result > 0
    check("insertion_sort_count returns positive int", is_positive_int, True)

    # 6. binary_search_count on a sorted list, value present at a known
    #    index: "index" matches, "comparison_count" is an int > 0.
    known_sorted = [{"val": v} for v in [5, 15, 25, 35, 45]]
    bs_result = binary_search_count(known_sorted, 25, "val")
    check("binary_search_count finds correct index", bs_result["index"], 2)
    bs_count_ok = type(bs_result["comparison_count"]) == int and bs_result["comparison_count"] > 0
    check("binary_search_count comparison_count is positive int", bs_count_ok, True)

    # 7. linear_search_count on a list for an absent value:
    #    "index" == -1 and "comparison_count" == len(records).
    ls_list = [{"val": v} for v in [1, 2, 3, 4, 5, 6]]
    ls_result = linear_search_count(ls_list, 999, "val")
    check("linear_search_count index is -1 for absent value", ls_result["index"], -1)
    check(
        "linear_search_count comparison_count equals list length",
        ls_result["comparison_count"],
        len(ls_list),
    )


if __name__ == "__main__":
    main()