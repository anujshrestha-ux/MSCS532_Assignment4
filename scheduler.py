"""Task scheduler simulation on one CPU.

Policies:
  fifo           first come, first served, no preemption (a deque)
  priority       preemptive priority scheduling with the heap priority queue
  priority+aging same, but waiting tasks gain +1 priority every
                 `aging_interval` time units they wait (uses change_priority)

Time is in whole units. The CPU re-decides every time a task arrives or
finishes. With aging it also re-decides every `aging_interval` units.
"""
import random
from collections import deque
from dataclasses import replace

from priority_queue import PriorityQueue, Task

MAX_PRIORITY = 10


def make_workload(n, seed=1, utilization=0.95):
    """n random tasks. About `utilization` of the CPU is needed over the arrival span."""
    rng = random.Random(seed)
    span = int(n * 4.5 / utilization)          # mean duration is 4.5
    tasks = []
    for i in range(n):
        arrival = rng.randint(0, span)
        duration = rng.randint(1, 8)
        priority = rng.randint(1, MAX_PRIORITY)
        deadline = arrival + duration + rng.randint(10, 80)
        tasks.append(Task(task_id=i, priority=priority, arrival_time=arrival,
                          deadline=deadline, duration=duration))
    return tasks


def simulate(tasks, policy="priority", aging_interval=20):
    tasks = sorted((replace(t) for t in tasks),
                   key=lambda t: (t.arrival_time, t.task_id))
    n = len(tasks)
    finish, first_run = {}, {}
    switches = 0
    t = 0

    if policy == "fifo":
        queue, i, last = deque(), 0, None
        while i < n or queue:
            if not queue:
                t = max(t, tasks[i].arrival_time)
            while i < n and tasks[i].arrival_time <= t:
                queue.append(tasks[i]); i += 1
            task = queue.popleft()
            first_run[task.task_id] = t
            switches += 1
            t += task.remaining
            task.remaining = 0
            finish[task.task_id] = t
    else:
        aging = policy == "priority+aging"
        pq, i, last = PriorityQueue(), 0, None
        while i < n or not pq.is_empty():
            if pq.is_empty():
                t = max(t, tasks[i].arrival_time)
            while i < n and tasks[i].arrival_time <= t:
                pq.insert(tasks[i]); i += 1
            if aging:
                for w in pq.tasks():
                    waited = t - w.arrival_time - (w.duration - w.remaining)
                    new_p = min(MAX_PRIORITY, w.base_priority + waited // aging_interval)
                    if new_p != w.priority:
                        pq.change_priority(w.task_id, new_p)
            task = pq.extract_max()
            first_run.setdefault(task.task_id, t)
            if task is not last:
                switches += 1
            next_arrival = tasks[i].arrival_time if i < n else None
            run = task.remaining
            if next_arrival is not None:
                run = min(run, next_arrival - t)
            if aging:
                run = min(run, aging_interval)
            t += run
            task.remaining -= run
            if task.remaining == 0:
                finish[task.task_id] = t
            else:
                pq.insert(task)
            last = task

    rows = []
    for task in tasks:
        f = finish[task.task_id]
        rows.append({
            "id": task.task_id, "base_priority": task.base_priority,
            "arrival": task.arrival_time, "duration": task.duration,
            "deadline": task.deadline, "finish": f,
            "wait": f - task.arrival_time - task.duration,
            "response": first_run[task.task_id] - task.arrival_time,
            "missed": f > task.deadline,
        })
    return rows, switches, t


def summarize(rows, switches, makespan):
    def avg(xs):
        xs = list(xs)
        return sum(xs) / len(xs) if xs else 0.0
    high = [r for r in rows if r["base_priority"] >= 8]
    low = [r for r in rows if r["base_priority"] <= 3]
    return {
        "avg_wait": avg(r["wait"] for r in rows),
        "max_wait": max(r["wait"] for r in rows),
        "avg_response": avg(r["response"] for r in rows),
        "avg_wait_high": avg(r["wait"] for r in high),
        "avg_wait_low": avg(r["wait"] for r in low),
        "max_wait_low": max((r["wait"] for r in low), default=0),
        "deadline_misses": sum(r["missed"] for r in rows),
        "switches": switches,
        "makespan": makespan,
    }
