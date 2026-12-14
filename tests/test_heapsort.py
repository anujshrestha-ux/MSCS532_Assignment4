import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from heapsort import Stats, build_max_heap, heapsort, is_max_heap
from sorts import merge_sort, quicksort


class HeapsortTests(unittest.TestCase):
    def check(self, data):
        self.assertEqual(heapsort(list(data)), sorted(data))
        self.assertEqual(merge_sort(list(data)), sorted(data))
        self.assertEqual(quicksort(list(data), seed=1), sorted(data))

    def test_edge_cases(self):
        for d in ([], [1], [2, 1], [1, 2], [3, 3, 3], [5, 1, 4, 1, 5, 9, 2, 6]):
            self.check(d)

    def test_orders(self):
        self.check(list(range(1000)))
        self.check(list(range(1000, 0, -1)))
        self.check([7] * 1000)

    def test_random_and_duplicates(self):
        rng = random.Random(1)
        for n in (10, 100, 1000):
            self.check([rng.randint(-500, 500) for _ in range(n)])
            self.check([rng.randint(0, 3) for _ in range(n)])

    def test_floats_and_strings(self):
        self.check([2.5, -1.0, 2.5, 0.0])
        self.check(["pear", "apple", "fig", "apple"])

    def test_build_heap_property(self):
        rng = random.Random(2)
        for n in (0, 1, 2, 7, 100, 999):
            a = [rng.randint(0, 50) for _ in range(n)]
            build_max_heap(a)
            self.assertTrue(is_max_heap(a))

    def test_build_heap_is_linear(self):
        for n in (1000, 4000, 16000):
            s = Stats()
            build_max_heap(random.Random(3).sample(range(10 * n), n), s)
            self.assertLess(s.comparisons, 3 * n)     # at most about 2n compares

    def test_comparisons_n_log_n(self):
        import math
        n = 4096
        for data in (list(range(n)), list(range(n, 0, -1)),
                     random.Random(4).sample(range(10 * n), n)):
            s = Stats()
            heapsort(list(data), s)
            self.assertLess(s.comparisons, 2 * n * math.log2(n) + 4 * n)
            self.assertGreater(s.comparisons, n * math.log2(n) * 0.8)

    def test_all_equal_is_linear(self):
        s = Stats()
        heapsort([5] * 4000, s)
        self.assertLess(s.comparisons, 4 * 4000)


if __name__ == "__main__":
    unittest.main()
