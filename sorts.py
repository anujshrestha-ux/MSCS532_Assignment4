"""Merge sort and randomized Quicksort, used to compare with Heapsort."""
import random


class Stats:
    def __init__(self):
        self.comparisons = 0


def merge_sort(a, stats=None):
    """Return a new sorted list. Top-down merge sort, O(n) extra space."""
    if len(a) <= 1:
        return a[:]
    mid = len(a) // 2
    left = merge_sort(a[:mid], stats)
    right = merge_sort(a[mid:], stats)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if stats:
            stats.comparisons += 1
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def _hoare(a, lo, hi, rng, stats):
    """Hoare partition around a random pivot. Returns j with a[lo..j] <= a[j+1..hi]."""
    p = rng.randint(lo, hi)
    a[lo], a[p] = a[p], a[lo]
    pivot = a[lo]
    i, j, c = lo - 1, hi + 1, 0
    while True:
        i += 1
        c += 1
        while a[i] < pivot:
            i += 1
            c += 1
        j -= 1
        c += 1
        while a[j] > pivot:
            j -= 1
            c += 1
        if i >= j:
            if stats:
                stats.comparisons += c
            return j
        a[i], a[j] = a[j], a[i]


def quicksort(a, stats=None, seed=None):
    """Sort list a in place with randomized Quicksort (Hoare partition).

    Smaller part first, explicit stack, so the stack stays O(log n).
    """
    rng = random.Random(seed)
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        while lo < hi:
            j = _hoare(a, lo, hi, rng, stats)
            if j - lo < hi - j:
                stack.append((j + 1, hi))
                hi = j
            else:
                stack.append((lo, j))
                lo = j + 1
    return a
