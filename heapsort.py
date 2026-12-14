"""Heapsort with an array-based binary max-heap.

For a heap stored in a list a[0..n-1]:
    parent(i) = (i - 1) // 2,  left(i) = 2i + 1,  right(i) = 2i + 2
Max-heap property: a[parent(i)] >= a[i] for every i > 0.

Steps:
  1. build_max_heap: sift down every internal node, from the last one to the root. O(n).
  2. Repeat n - 1 times: swap the root (the maximum) with the last heap element,
     shrink the heap by one, and sift the new root down. O(log n) each.
Everything happens inside the input list, so the extra space is O(1).
"""


class Stats:
    """Optional counter for key comparisons."""

    def __init__(self):
        self.comparisons = 0


def sift_down(a, i, n, stats=None):
    """Restore the max-heap property below index i in the heap a[0..n-1]."""
    item = a[i]
    while True:
        child = 2 * i + 1
        if child >= n:
            break
        if stats:
            stats.comparisons += 1
        if child + 1 < n and a[child + 1] > a[child]:
            child += 1
        if stats:
            stats.comparisons += 1
        if a[child] <= item:
            break
        a[i] = a[child]          # move the larger child up (no swap needed)
        i = child
    a[i] = item


def build_max_heap(a, stats=None):
    """Turn list a into a max-heap in place. O(n)."""
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n, stats)


def is_max_heap(a, n=None):
    """Check the max-heap property (used by the tests)."""
    n = len(a) if n is None else n
    return all(a[(i - 1) // 2] >= a[i] for i in range(1, n))


def heapsort(a, stats=None):
    """Sort list a in place in ascending order and return it."""
    n = len(a)
    build_max_heap(a, stats)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]    # largest remaining element goes to its final spot
        sift_down(a, 0, end, stats)
    return a
