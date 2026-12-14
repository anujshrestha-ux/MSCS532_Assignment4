"""Compare Heapsort, Merge sort and randomized Quicksort.

Writes results_sorts.csv and results_sorts.png.
"""
import csv
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import heapsort as hs
import sorts

SIZES = [1000, 2000, 4000, 8000, 16000]
KINDS = ["random", "sorted", "reverse", "repeated"]


def make_data(kind, n):
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    rng = random.Random(42)
    if kind == "repeated":
        return [rng.randint(0, 9) for _ in range(n)]
    return [rng.randint(0, n * 10) for _ in range(n)]


ALGOS = {
    "heapsort": lambda a, s=None: hs.heapsort(a, s),
    "merge sort": lambda a, s=None: sorts.merge_sort(a, s),
    "quicksort": lambda a, s=None: sorts.quicksort(a, s, seed=1),
}


def best_ms(fn, data, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        copy = data[:]
        t = time.perf_counter()
        fn(copy)
        best = min(best, time.perf_counter() - t)
    return best * 1000


def main():
    rows = []
    print(f"{'data':9}{'n':>7} {'algorithm':11}{'time_ms':>10}{'compares':>11}")
    for kind in KINDS:
        for n in SIZES:
            data = make_data(kind, n)
            for name, fn in ALGOS.items():
                ms = best_ms(fn, data)
                st = hs.Stats()
                fn(data[:], st)
                rows.append((kind, n, name, round(ms, 2), st.comparisons))
                print(f"{kind:9}{n:7} {name:11}{ms:10.2f}{st.comparisons:11}")
    with open("results_sorts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "n", "algorithm", "time_ms", "comparisons"])
        w.writerows(rows)

    fig, axes = plt.subplots(1, 4, figsize=(15, 3.9), sharex=True)
    for ax, kind in zip(axes, KINDS):
        for name in ALGOS:
            pts = [(r[1], r[3]) for r in rows if r[0] == kind and r[2] == name]
            ax.plot(*zip(*pts), marker="o", label=name)
        ax.set_title(kind); ax.set_xlabel("n")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xticks(SIZES); ax.set_xticklabels([str(x) for x in SIZES], rotation=45)
        ax.minorticks_off(); ax.grid(alpha=0.3)
    axes[0].set_ylabel("time (ms, log scale)"); axes[0].legend()
    plt.tight_layout()
    plt.savefig("results_sorts.png", dpi=200)


if __name__ == "__main__":
    main()
