import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from priority_queue import Task
from scheduler import make_workload, simulate, summarize


class SchedulerTests(unittest.TestCase):
    def run_all(self, policy, tasks):
        rows, sw, end = simulate(tasks, policy)
        return {r["id"]: r for r in rows}, end

    def test_every_task_finishes_and_cpu_time_adds_up(self):
        tasks = make_workload(300, seed=3)
        for policy in ("fifo", "priority", "priority+aging"):
            rows, end = self.run_all(policy, tasks)
            self.assertEqual(len(rows), 300)
            for r in rows.values():
                self.assertGreaterEqual(r["finish"], r["arrival"] + r["duration"])
                self.assertGreaterEqual(r["wait"], 0)

    def test_high_priority_arrival_preempts(self):
        tasks = [Task(0, 1, arrival_time=0, deadline=100, duration=10),
                 Task(1, 9, arrival_time=2, deadline=100, duration=3)]
        rows, _ = self.run_all("priority", tasks)
        self.assertEqual(rows[1]["finish"], 5)        # runs right when it arrives
        self.assertEqual(rows[0]["finish"], 13)       # resumed afterwards
        rows, _ = self.run_all("fifo", tasks)
        self.assertEqual(rows[0]["finish"], 10)       # no preemption in FIFO

    def test_aging_helps_low_priority(self):
        tasks = make_workload(400, seed=5)
        r1, s1, e1 = simulate(tasks, "priority")
        r2, s2, e2 = simulate(tasks, "priority+aging", aging_interval=20)
        self.assertLessEqual(summarize(r2, s2, e2)["max_wait_low"],
                             summarize(r1, s1, e1)["max_wait_low"])

    def test_input_tasks_not_modified(self):
        tasks = make_workload(50, seed=1)
        before = [(t.priority, t.remaining) for t in tasks]
        simulate(tasks, "priority+aging")
        self.assertEqual(before, [(t.priority, t.remaining) for t in tasks])

    def test_idle_gap(self):
        tasks = [Task(0, 5, arrival_time=0, deadline=10, duration=2),
                 Task(1, 5, arrival_time=50, deadline=70, duration=2)]
        rows, end = self.run_all("priority", tasks)
        self.assertEqual(rows[1]["finish"], 52)
        self.assertEqual(end, 52)


if __name__ == "__main__":
    unittest.main()
