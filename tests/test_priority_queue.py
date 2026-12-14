import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from priority_queue import PriorityQueue, Task


def T(i, p, arrival=0, deadline=100, **kw):
    return Task(task_id=i, priority=p, arrival_time=arrival, deadline=deadline, **kw)


class PriorityQueueTests(unittest.TestCase):
    def test_empty(self):
        q = PriorityQueue()
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.extract_max()
        with self.assertRaises(IndexError):
            q.peek()

    def test_order_by_priority(self):
        q = PriorityQueue()
        for i, p in enumerate([3, 9, 1, 7, 5]):
            q.insert(T(i, p))
        self.assertEqual([q.extract_max().priority for _ in range(5)], [9, 7, 5, 3, 1])
        self.assertTrue(q.is_empty())

    def test_tie_break_deadline_then_arrival_then_id(self):
        q = PriorityQueue()
        q.insert(T(1, 5, arrival=0, deadline=50))
        q.insert(T(2, 5, arrival=0, deadline=20))   # earlier deadline wins
        q.insert(T(3, 5, arrival=0, deadline=20))   # same deadline: smaller id first
        self.assertEqual([q.extract_max().task_id for _ in range(3)], [2, 3, 1])

    def test_duplicate_id_rejected(self):
        q = PriorityQueue()
        q.insert(T(1, 5))
        with self.assertRaises(ValueError):
            q.insert(T(1, 6))

    def test_increase_and_decrease_key(self):
        q = PriorityQueue()
        for i, p in enumerate([5, 4, 3, 2, 1]):
            q.insert(T(i, p))
        q.increase_key(4, 10)                       # lowest becomes highest
        self.assertEqual(q.peek().task_id, 4)
        q.decrease_key(4, 0)                        # and then lowest again
        self.assertEqual(q.peek().task_id, 0)
        self.assertTrue(q.check_invariant())
        with self.assertRaises(ValueError):
            q.increase_key(0, 1)
        with self.assertRaises(ValueError):
            q.decrease_key(0, 99)
        with self.assertRaises(KeyError):
            q.change_priority(999, 1)

    def test_remove(self):
        q = PriorityQueue()
        for i in range(10):
            q.insert(T(i, i))
        self.assertEqual(q.remove(4).task_id, 4)
        self.assertNotIn(4, q)
        self.assertEqual(len(q), 9)
        self.assertTrue(q.check_invariant())

    def test_heapify_matches_inserts(self):
        rng = random.Random(1)
        tasks = [T(i, rng.randint(1, 10), deadline=rng.randint(1, 50)) for i in range(200)]
        a = PriorityQueue.heapify(tasks)
        b = PriorityQueue()
        for t in tasks:
            b.insert(t)
        self.assertTrue(a.check_invariant())
        self.assertEqual([a.extract_max().task_id for _ in range(200)],
                         [b.extract_max().task_id for _ in range(200)])

    def test_random_operations_against_reference(self):
        rng = random.Random(7)
        q, ref, next_id = PriorityQueue(), {}, 0
        key = lambda t: (t.priority, -t.deadline, -t.arrival_time, -t.task_id)
        for _ in range(5000):
            r = rng.random()
            if r < 0.45 or not ref:
                t = T(next_id, rng.randint(1, 10), rng.randint(0, 20), rng.randint(20, 90))
                q.insert(t); ref[t.task_id] = t; next_id += 1
            elif r < 0.7:
                got = q.extract_max()
                want = max(ref.values(), key=key)
                self.assertEqual(got.task_id, want.task_id)
                del ref[want.task_id]
            else:
                tid = rng.choice(list(ref))
                q.change_priority(tid, rng.randint(1, 10))   # same object, so ref changes too
            self.assertTrue(q.check_invariant())
        self.assertEqual(len(q), len(ref))


if __name__ == "__main__":
    unittest.main()
