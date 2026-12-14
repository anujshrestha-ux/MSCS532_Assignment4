---
title: "Assignment 4: Heap Data Structures: Implementation, Analysis, and Applications"
author: "Anuj Shrestha"
date: "MSCS-532-B01, Algorithms and Data Structures, University of the Cumberlands"
---

# Overview

This report covers two things. Part 1 implements Heapsort, analyzes its time and space cost, and compares it with Merge Sort and Quicksort. Part 2 implements a priority queue on a binary heap, uses it in a task scheduler simulation, and analyzes the cost of each queue operation.

All code is in this repository. The 21 unit tests pass. The benchmarks can be rerun with the commands in the README. All timings come from one machine, so only the trends are meaningful.

# Part 1: Heapsort

## 1.1 Implementation

The file `heapsort.py` sorts a Python list in place using an array-based binary max-heap, following Williams (1964). For a list `a` with `n` items, the node at index `i` has:

- parent at index $\lfloor (i-1)/2 \rfloor$
- left child at index $2i+1$
- right child at index $2i+2$

The max-heap property says every parent is at least as large as its children. So the largest item is always at index 0.

The algorithm has two phases:

1. **Build the max-heap** (`build_max_heap`). Call `sift_down` on every internal node, starting from the last one and moving back to the root.
2. **Extract the maximum, n - 1 times.** Swap the root with the last item of the heap. The largest item is now in its final position, so shrink the heap by one. Then call `sift_down` on the new root to restore the heap property.

`sift_down` is iterative. It moves the larger child up until the item fits, and it stops early when the item is at least as large as both children. This avoids recursion and uses no extra memory. The tests check that the output matches Python's `sorted()` for empty, one-item, sorted, reverse-sorted, all-equal, random, and duplicate-heavy inputs, and for floats and strings. They also check the heap property after the build phase.

## 1.2 Analysis

**Cost of one sift-down.** A heap with $n$ items is a complete binary tree, so its height is $\lfloor \log_2 n \rfloor$. A sift-down from a node of height $h$ does at most $h$ steps. Each step costs a constant number of comparisons.

**Phase 1: building the heap is O(n).** At most $\lceil n/2^{h+1} \rceil$ nodes have height $h$. A sift-down from such a node costs $O(h)$. The total is

$$\sum_{h=0}^{\lfloor \log_2 n \rfloor} \left\lceil \frac{n}{2^{h+1}} \right\rceil O(h) = O\!\left(n \sum_{h=0}^{\infty} \frac{h}{2^{h}}\right) = O(n),$$

because $\sum_{h \ge 0} h/2^h = 2$ (Cormen et al., 2022). Most nodes are near the bottom and move very little. This bottom-up build is due to Floyd (1964). Building by inserting items one at a time would cost $O(n \log n)$.

**Phase 2: extraction is O(n log n).** There are $n-1$ extractions. Each does one swap and one sift-down from the root, which costs at most $\log_2 n$ steps. So phase 2 costs $O(n \log n)$.

**Total.** $O(n) + O(n \log n) = O(n \log n)$.

### Worst, average and best case

| Case | Time | Reason |
|---|---|---|
| Worst | $\Theta(n \log n)$ | Every sift-down may go to the bottom. The bound above holds for every input. |
| Average | $\Theta(n \log n)$ | The item taken from the end of the heap is usually small, so it sinks almost to the bottom. Schaffer and Sedgewick (1993) show the average number of key moves is about $n \lg n$. |
| Best (distinct keys) | $\Theta(n \log n)$ | The same authors show that even the best heap needs about $\frac{1}{2} n \lg n$ moves. There is no input of distinct keys where Heapsort becomes linear. |
| Best (all keys equal) | $O(n)$ | My `sift_down` stops as soon as no child is larger, so each sift-down ends at once. The tests confirm that all-equal input takes fewer than $4n$ comparisons. |

**Why $O(n \log n)$ in all cases.** The input order does not decide how much work each phase does. The shape of the heap is always a complete tree, whatever the data. Phase 2 always runs $n-1$ times and each run can cost up to the height $\log_2 n$. For distinct keys, the cost cannot drop far below that either, as the best-case result shows. Heapsort has no "lucky" input like an already-sorted array for Insertion Sort. Any comparison sort also needs at least $\log_2(n!) = \Omega(n \log n)$ comparisons in the worst case, so Heapsort is asymptotically optimal.

**Space.** Heapsort needs $O(1)$ extra space. The heap lives inside the input list, and the only extra variables are a few indices and one saved item. Overheads to mention:

- It is **not stable**. Equal keys can change their relative order, because items are swapped across the array.
- It has **poor cache locality**. The parent and child indices jump around memory (index $i$ to index $2i+1$), unlike Merge Sort or Quicksort, which scan neighboring items.

For comparison, Merge Sort uses $O(n)$ extra space and Quicksort uses $O(\log n)$ stack space.

## 1.3 Empirical comparison

I compared Heapsort with Merge Sort (top-down, returns a new list) and randomized Quicksort (Hoare partition, in place; Hoare, 1962). The inputs were random, already sorted, reverse sorted, and "repeated" (only 10 distinct values). Sizes went from 1,000 to 16,000. Time is the best of 3 runs. Comparisons were counted in a separate run. The full data is in `results_sorts.csv`.

| Input, n = 16,000 | Heapsort time | Merge sort time | Quicksort time | Heapsort compares | Merge compares | Quicksort compares |
|---|---|---|---|---|---|---|
| Random | 26.19 ms | 21.20 ms | 21.42 ms | 397,754 | 203,311 | 343,831 |
| Sorted | 25.85 ms | 13.36 ms | 17.64 ms | 410,958 | 110,912 | 324,427 |
| Reverse sorted | 23.92 ms | 13.42 ms | 18.23 ms | 384,452 | 112,704 | 328,504 |
| Repeated (10 values) | 21.98 ms | 19.51 ms | 18.39 ms | 367,286 | 196,529 | 258,778 |

![Running time by input size and input type (log scale on both axes).](results_sorts.png)

**What the results show**

1. **Heapsort is almost the same on every input.** Its time at $n = 16{,}000$ was between 22 and 26 ms for all four input types, and its comparisons were between 367,000 and 411,000. This matches the theory that the order of the input barely matters. Its comparison count is about $1.6$ to $1.8$ times $n \log_2 n$ (here $n \log_2 n \approx 223{,}500$), close to the roughly $2n\lg n$ comparisons expected for this version of Heapsort.
2. **Doubling n roughly doubles the time.** From 8,000 to 16,000 random items, the time went from 12.39 ms to 26.19 ms, a factor of 2.1. That is what $O(n \log n)$ predicts.
3. **Heapsort was the slowest of the three in every test.** On random input it was about 22 percent slower than Quicksort (26.19 against 21.42 ms) and about 24 percent slower than Merge Sort. On sorted input it was about 1.5 times slower than Quicksort and 1.9 times slower than Merge Sort.
4. **Merge Sort and Quicksort do better on ordered input.** Merge Sort needed only about half the comparisons on sorted input (110,912 against 203,311 on random), because one run is exhausted early in each merge. Quicksort's pivots also split ordered data well when chosen at random.
5. **Heapsort makes about twice as many comparisons as Merge Sort.** At $n = 16{,}000$ on random data, Heapsort needed 397,754 and Merge Sort needed 203,311. Each sift-down step compares the two children and then compares the winner with the moving item.

### Differences between theory and measurements

- **All three are $O(n \log n)$, but they are not equal in practice.** The big-O view hides the constant: about $2 n\lg n$ comparisons for Heapsort, about $n\lg n$ for Merge Sort, and about $1.4 n\lg n$ for Quicksort in theory. The measured comparison counts match this ordering.
- **Comparisons do not fully explain the time.** On random input, Heapsort makes about 96 percent more comparisons than Merge Sort but is only about 24 percent slower. Against Quicksort it makes about 16 percent more comparisons but is about 22 percent slower. That second gap hints at Heapsort's poor memory access pattern. Python's overhead per operation is large and hides much of the hardware effect. In C or C++, the cache behavior of Heapsort would likely matter more on large arrays. I did not test that.
- **Heapsort's strength is its guarantee.** It has a worst case of $O(n \log n)$ and uses $O(1)$ space. Quicksort can degrade to $O(n^2)$ without a good pivot rule, and Merge Sort needs $O(n)$ extra space. That is why some library sorts switch to Heapsort when Quicksort recursion gets too deep.

# Part 2: Priority Queue and Scheduler

## 2.1 Design

**Data structure: a Python list used as a binary heap.** The heap is a complete binary tree, so it fits in an array with no gaps. I chose the array for these reasons:

- Parent and child positions come from simple index arithmetic. There are no node objects and no pointers.
- Memory is contiguous and compact.
- The tree is always complete, so its height is always $\lfloor \log_2 n \rfloor$, and every operation has a guaranteed $O(\log n)$ bound.
- Python's list grows automatically, and appending is $O(1)$ amortized.

**Max-heap.** Each task has a numeric priority, and a larger number means more urgent. The scheduler always needs the most urgent task, so a max-heap is the natural fit. Ties are broken in this order: earlier deadline first, then earlier arrival, then smaller task id. This makes the order fully defined, so runs are repeatable.

**Task class.** `Task` (in `priority_queue.py`) stores the task id, priority, arrival time, deadline, duration, remaining time, and base priority. The base priority is the priority at arrival. It is used by aging, described below. The `priority` field is the current priority and can change while the task waits.

**Position map.** The queue also keeps a dictionary from task id to heap index. It is updated on every swap. This is the design choice that makes `increase_key` and `decrease_key` fast. Without it, finding a task inside the heap would take a scan of $O(n)$.

## 2.2 Core operations and their complexity

| Operation | Time | How it works |
|---|---|---|
| `insert(task)` | $O(\log n)$ | Append the task at the end, then sift it up while it is larger than its parent. The task moves up at most one level per step, and there are at most $\lfloor \log_2 n \rfloor$ levels. |
| `extract_max()` | $O(\log n)$ | Swap the root with the last item, remove the last item, then sift the new root down. At most $\lfloor \log_2 n \rfloor$ steps. |
| `peek()` | $O(1)$ | Return the root. |
| `change_priority(id, p)`, `increase_key`, `decrease_key` | $O(\log n)$ | Look up the index in $O(1)$ using the map. If the priority went up, sift up. If it went down, sift down. Only one direction is needed, and each is at most the height. |
| `remove(id)` | $O(\log n)$ | Swap with the last item, delete it, and fix the moved item in whichever direction is needed. |
| `is_empty()`, `len()` | $O(1)$ | Check the list length. |
| `heapify(tasks)` | $O(n)$ | The same bottom-up build as in Heapsort. |

The proofs are all the same idea. A move in the heap touches one node per level, and a complete tree with $n$ nodes has $\lfloor \log_2 n \rfloor + 1$ levels. `increase_key` on a task near the bottom may climb to the root. `decrease_key` on a task near the top may fall to a leaf. Both are bounded by the height.

The space cost is $O(n)$ for the heap and $O(n)$ for the position map.

The tests (`tests/test_priority_queue.py`) check empty-queue errors, ordering, tie-breaking, duplicate ids, `increase_key` and `decrease_key` (including wrong-direction errors), `remove`, `heapify`, and a run of 5,000 random inserts, extractions and priority changes compared with a simple reference at every step. They also verify the heap property and the position map after each operation.

## 2.3 Scheduler simulation

`scheduler.py` simulates one CPU. Time moves in whole units. The CPU picks a new task whenever a task arrives or finishes. I compared three policies:

- **fifo.** First come, first served, with no preemption. It uses a plain queue.
- **priority.** Preemptive priority scheduling with the heap. When a more urgent task arrives, it takes the CPU, and the interrupted task goes back into the heap with its remaining time.
- **priority+aging.** The same, but a task that waits gains +1 priority for every 20 time units it has waited, up to a maximum of 10. This calls `change_priority` on the waiting tasks, so it uses the `increase_key` operation. Aging is meant to stop starvation of low-priority tasks. In this mode, the CPU also re-decides at least every 20 units.

**Workload.** 2,000 random tasks, one fixed seed. Durations are 1 to 8, priorities are 1 to 10, and arrivals are spread so that the CPU is about 95 percent busy. This is a heavy load, so a queue builds up. A deadline is the arrival time plus the duration plus a random slack of 10 to 80. The deadline is not linked to priority. "Wait" means finish time minus arrival time minus duration.

| Policy | Avg wait | Max wait | Avg wait, high priority (8 to 10) | Avg wait, low priority (1 to 3) | Max wait, low priority | Missed deadlines | Task switches | Makespan |
|---|---|---|---|---|---|---|---|---|
| fifo | 38.32 | 134 | 38.74 | 36.08 | 123 | 787 | 2,000 | 9,486 |
| priority | 38.84 | 1,038 | 1.29 | 115.76 | 1,038 | 367 | 2,691 | 9,486 |
| priority+aging | 38.88 | 191 | 8.66 | 74.74 | 191 | 727 | 2,532 | 9,486 |

![Left: priority queue cost against queue size. Right: average waiting time by priority class for each policy.](results_pq.png)

**Observations**

1. **The average wait is the same for all three policies** (about 38 to 39). The CPU never idles while tasks are waiting, so a priority rule only decides who waits, not how much total waiting there is. The makespan is also identical, 9,486.
2. **Priority scheduling moves the waiting onto low-priority tasks.** High-priority tasks waited 1.29 units on average, about 30 times less than under FIFO (38.74). Low-priority tasks waited 115.76, about 3.2 times more than under FIFO (36.08).
3. **Without aging, some tasks wait very long.** The longest wait was 1,038, nearly 8 times the FIFO maximum of 134. This is the starvation problem of plain priority scheduling.
4. **Aging fixes most of that.** The longest wait fell from 1,038 to 191 (an 82 percent cut). The cost is that high-priority tasks now wait 8.66 on average instead of 1.29. So aging is a trade between fairness and responsiveness. The interval of 20 is a tuning knob. I tried only one value.
5. **Switching costs more with priority.** There were 2,691 task switches with plain priority and 2,532 with aging, against 2,000 for FIFO. Preemption adds about 35 percent more switches in this run.
6. **Missed deadlines were lowest with plain priority** (367, against 787 for FIFO). I would not read this as a general rule. It happens here because the policy concentrates all the waiting on a few low-priority tasks, so most tasks meet their deadline while a minority miss by a lot. Deadlines in my workload do not depend on priority. If urgent tasks had tighter deadlines, the picture could change. Aging returned the count to 727, close to FIFO.

These numbers come from one random workload. I did not repeat the run with other seeds, so small differences should not be over-read. The large gaps (waiting for high and low priority, the maximum wait with and without aging) are big enough to trust as trends.

## 2.4 Queue operations in practice

To check the $O(\log n)$ claim, I timed $n$ inserts followed by $n$ extractions for three queues: the heap, an unsorted list (insert is $O(1)$, extraction scans the list, $O(n)$), and a sorted list (insert uses binary search and a shift, $O(n)$, extraction is $O(1)$).

| n | Heap (ms) | Unsorted list (ms) | Sorted list (ms) | Heap `change_priority` (µs per call) |
|---|---|---|---|---|
| 500 | 2.7 | 4.4 | 0.2 | 1.37 |
| 1,000 | 5.9 | 17.5 | 0.5 | 1.05 |
| 2,000 | 13.2 | 69.4 | 1.2 | 1.12 |
| 4,000 | 29.8 | 280.1 | 3.4 | 1.13 |
| 8,000 | 70.9 | 1,154.7 | 10.3 | 1.43 |

- **The growth rates match the theory.** When $n$ grew 16 times (500 to 8,000), the unsorted list became about 262 times slower, close to the $16^2 = 256$ of a quadratic. The heap became about 26 times slower, close to the 23 times that $n \log n$ predicts.
- **`change_priority` stayed at about 1 µs** from 500 to 8,000 tasks. That is consistent with a logarithmic cost: it hardly moves while $n$ grows 16 times.

### Difference between theory and measurements

The sorted list was the fastest in this test, even though each of its inserts costs $O(n)$. There are two reasons. First, `bisect.insort` moves items with a fast memory copy written in C. Second, my heap pays for Python-level tuple comparisons on every step. At these sizes the small constant of the sorted list beats the better growth rate of the heap. The sorted list's growth is still faster: from 4,000 to 8,000 it grew 3.0 times, against 2.4 times for the heap. I did not test larger sizes, so I cannot say where the heap overtakes it. A sorted list also has no fast way to change a priority, since the item must be found and moved, which is $O(n)$. The heap's $O(\log n)$ `change_priority` is the reason to choose it for a scheduler that uses aging.

# Conclusions

- Heapsort has $O(n \log n)$ time in every case, uses $O(1)$ extra space, and showed almost no change between sorted, reverse, random and repeated inputs. In practice it was slower than Merge Sort and Quicksort in every test, because it does about twice as many comparisons as Merge Sort and jumps around memory.
- A binary heap stored in an array gives $O(\log n)$ insert, extract, and priority change, with a position map for fast lookup. The measured growth agreed with these bounds.
- In the scheduler, priority scheduling makes urgent tasks wait about 30 times less, but one low-priority task waited 1,038 units. Aging, which relies on `increase_key`, cut that to 191 at the cost of slower service for urgent tasks.
- The theory predicted every trend. The differences came from constant factors, mostly because the code runs in Python.

# References

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4th ed.). MIT Press.

Floyd, R. W. (1964). Algorithm 245: Treesort 3. *Communications of the ACM, 7*(12), 701.

Hoare, C. A. R. (1962). Quicksort. *The Computer Journal, 5*(1), 10–16. https://doi.org/10.1093/comjnl/5.1.10

Schaffer, R., & Sedgewick, R. (1993). The analysis of heapsort. *Journal of Algorithms, 15*(1), 76–100.

Williams, J. W. J. (1964). Algorithm 232: Heapsort. *Communications of the ACM, 7*(6), 347–348. https://doi.org/10.1145/512274.512284
