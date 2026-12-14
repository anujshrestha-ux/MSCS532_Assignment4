"""Priority queue benchmark and scheduler comparison.

Part 1: heap priority queue against two simple list-based queues.
Part 2: scheduling policies on a heavy random workload.
Writes results_pq.csv, results_scheduler.csv and results_pq.png.
"""
import bisect
import csv
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from priority_queue import PriorityQueue, Task, _key
from scheduler import make_workload, simulate, summarize


class UnsortedListPQ:
    """insert O(1), extract_max O(n) (scan the whole list)."""
    def __init__(self): self.a = []
    def insert(self, item): self.a.append(item)
    def extract_max(self):
        m = max(self.a)
        self.a.remove(m)
        return m


class SortedListPQ:
    """insert O(n) (binary search, then shift), extract_max O(1)."""
    def __init__(self): self.a = []
    def insert(self, item): bisect.insort(self.a, item)
    def extract_max(self): return self.a.pop()


def tasks_for(n):
    rng = random.Random(5)
    return [Task(i, rng.randint(1, 10), rng.randint(0, 100), rng.randint(100, 400)) for i in range(n)]


def run_heap(tasks):
    q = PriorityQueue()
    for t in tasks:
        q.insert(t)
    while not q.is_empty():
        q.extract_max()


def run_list(cls, tasks):
    q = cls()
    for t in tasks:
        q.insert((_key(t), t.task_id))
    for _ in tasks:
        q.extract_max()


def best_ms(fn, repeats=2):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best * 1000


def part1():
    sizes = [500, 1000, 2000, 4000, 8000]
    rows = []
    print("Part 1: n inserts then n extract_max (total ms)")
    print(f"{'n':>6}{'heap':>10}{'unsorted':>11}{'sorted':>10}{'heap change_key(us)':>22}")
    for n in sizes:
        tasks = tasks_for(n)
        h = best_ms(lambda: run_heap(tasks))
        u = best_ms(lambda: run_list(UnsortedListPQ, tasks))
        s = best_ms(lambda: run_list(SortedListPQ, tasks))
        q = PriorityQueue()
        for t in tasks:
            q.insert(t)
        rng = random.Random(1)
        picks = [(rng.randrange(n), rng.randint(1, 10)) for _ in range(2000)]
        a = time.perf_counter()
        for tid, p in picks:
            q.change_priority(tid, p)
        ck = (time.perf_counter() - a) / len(picks) * 1e6
        rows.append((n, h, u, s, ck))
        print(f"{n:6}{h:10.1f}{u:11.1f}{s:10.1f}{ck:22.2f}")
    with open("results_pq.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "heap_ms", "unsorted_list_ms", "sorted_list_ms", "heap_change_priority_us"])
        w.writerows(rows)
    return rows


def part2():
    tasks = make_workload(2000, seed=1)
    rows = []
    print("\nPart 2: scheduling 2,000 tasks at about 95% utilization")
    names = ["avg_wait", "max_wait", "avg_wait_high", "avg_wait_low", "max_wait_low",
             "deadline_misses", "switches", "makespan"]
    print(f"{'policy':16}" + "".join(f"{n:>16}" for n in names))
    for policy in ("fifo", "priority", "priority+aging"):
        r, sw, end = simulate(tasks, policy, aging_interval=20)
        s = summarize(r, sw, end)
        rows.append((policy, *[round(s[n], 2) for n in names]))
        print(f"{policy:16}" + "".join(f"{s[n]:16.2f}" for n in names))
    with open("results_scheduler.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["policy"] + names)
        w.writerows(rows)
    return rows


def main():
    r1, r2 = part1(), part2()
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    n = [r[0] for r in r1]
    ax[0].plot(n, [r[1] for r in r1], marker="o", label="heap")
    ax[0].plot(n, [r[2] for r in r1], marker="s", label="unsorted list (scan)")
    ax[0].plot(n, [r[3] for r in r1], marker="^", label="sorted list (insort)")
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    ax[0].set_xticks(n); ax[0].set_xticklabels([str(x) for x in n], rotation=45); ax[0].minorticks_off()
    ax[0].set_xlabel("number of tasks n"); ax[0].set_ylabel("n inserts + n extracts (ms)")
    ax[0].set_title("Priority queue cost"); ax[0].legend(); ax[0].grid(alpha=0.3)
    pol = [r[0] for r in r2]
    x = range(len(pol))
    ax[1].bar([i - 0.2 for i in x], [r[3] for r in r2], 0.4, label="high priority (8-10)")
    ax[1].bar([i + 0.2 for i in x], [r[4] for r in r2], 0.4, label="low priority (1-3)")
    ax[1].set_xticks(list(x)); ax[1].set_xticklabels(pol)
    ax[1].set_ylabel("average waiting time"); ax[1].set_title("Waiting time by priority class")
    ax[1].legend(); ax[1].grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig("results_pq.png", dpi=200)


if __name__ == "__main__":
    main()
