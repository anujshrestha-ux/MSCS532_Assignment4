# Assignment 4: Heap Data Structures: Implementation, Analysis, and Applications

MSCS-532-B01, Algorithms and Data Structures, University of the Cumberlands.

This repository has Python code, tests, benchmarks, and a report for:

1. **Heapsort**, compared with Merge Sort and randomized Quicksort.
2. **A priority queue** on an array-based binary max-heap, with a `Task` class and a task scheduler simulation.

The full analysis is in [report.md](report.md) (also provided as `Assignment_4_Anuj_Shrestha.docx`).

## Files

| File | Purpose |
|---|---|
| `heapsort.py` | Heapsort: `build_max_heap`, `sift_down`, `heapsort` |
| `sorts.py` | Merge sort and randomized Quicksort for the comparison |
| `priority_queue.py` | `Task` class and `PriorityQueue` (insert, extract_max, increase_key, decrease_key, remove, is_empty, heapify) |
| `scheduler.py` | Scheduler simulation: FIFO, priority, and priority with aging |
| `tests/` | Unit tests for all modules (21 tests) |
| `benchmark_sorts.py` | Heapsort, Merge sort and Quicksort timing and comparison counts |
| `benchmark_pq.py` | Priority queue timing and the scheduler comparison |
| `results_*.csv`, `results_*.png` | Saved benchmark output |
| `report.md`, `Assignment_4_Anuj_Shrestha.docx` | Design, analysis, and results |

## How to run

Python 3.9 or newer. The tests need no extra packages. The benchmarks need matplotlib.

```
py -m pip install matplotlib
py -m unittest discover -s tests -v
py benchmark_sorts.py
py benchmark_pq.py
```

On macOS or Linux, use `python3` instead of `py`. Each benchmark takes about 20 to 60 seconds.

Small example:

```python
from priority_queue import PriorityQueue, Task

q = PriorityQueue()
q.insert(Task(task_id=1, priority=3, arrival_time=0, deadline=50, duration=4))
q.insert(Task(task_id=2, priority=9, arrival_time=1, deadline=20, duration=2))
q.increase_key(1, 10)          # task 1 is now the most urgent
print(q.extract_max().task_id) # 1
```

## Summary of findings

**Heapsort**
- Time is O(n log n) in the worst, average and best case (for distinct keys). Build-heap is O(n), and the n - 1 extractions cost O(log n) each.
- Space is O(1) extra. It is in place, but not stable.
- At n = 16,000 its time was about the same for random, sorted, reverse and repeated input (22 to 26 ms).
- It was the slowest of the three sorts in every test. It makes about twice as many comparisons as Merge Sort (397,754 against 203,311 on random input) and has poor cache locality.

**Priority queue**
- Insert, extract_max, increase_key, decrease_key and remove are O(log n). Peek and is_empty are O(1). A position map (task id to heap index) makes priority changes O(log n) instead of O(n).
- Measured `change_priority` stayed at about 1 microsecond from 500 to 8,000 tasks.

**Scheduler (2,000 tasks, about 95 percent load)**
- Average waiting time is about the same for all policies (38 to 39).
- Priority scheduling cut the average wait of high-priority tasks from 38.7 to 1.3, but the longest wait grew from 134 to 1,038.
- Aging (which uses increase_key) cut the longest wait to 191, with high-priority tasks waiting 8.7 on average.

Timings come from one machine and one random workload and will differ on yours. The trends should match.
