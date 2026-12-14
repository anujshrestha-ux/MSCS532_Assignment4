"""Priority queue built on an array-based binary max-heap.

The queue holds Task objects. The task with the highest priority is served
first. Ties are broken by the earlier deadline, then the earlier arrival,
then the smaller task id, so the order is always fully defined.

A dictionary maps task_id -> index in the heap array. With it, finding a
task to change its priority takes O(1) instead of O(n).

Costs (n = number of tasks in the queue):
    insert           O(log n)
    extract_max      O(log n)
    peek             O(1)
    change_priority  O(log n)   (also increase_key and decrease_key)
    remove           O(log n)
    is_empty, len    O(1)
    heapify (build)  O(n)
"""
from dataclasses import dataclass


@dataclass
class Task:
    task_id: int
    priority: int            # current priority, higher means more urgent
    arrival_time: int = 0
    deadline: int = 0
    duration: int = 1        # total CPU time needed
    remaining: int = -1      # CPU time still needed (set from duration)
    base_priority: int = -1  # priority at arrival (used by aging)
    name: str = ""

    def __post_init__(self):
        if self.remaining < 0:
            self.remaining = self.duration
        if self.base_priority < 0:
            self.base_priority = self.priority


def _key(t):
    """Larger key = served first."""
    return (t.priority, -t.deadline, -t.arrival_time, -t.task_id)


class PriorityQueue:
    def __init__(self):
        self._heap = []
        self._pos = {}          # task_id -> index in self._heap

    # ---- helpers -------------------------------------------------------
    def _swap(self, i, j):
        h = self._heap
        h[i], h[j] = h[j], h[i]
        self._pos[h[i].task_id] = i
        self._pos[h[j].task_id] = j

    def _sift_up(self, i):
        h = self._heap
        while i > 0:
            parent = (i - 1) // 2
            if _key(h[i]) > _key(h[parent]):
                self._swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i):
        h, n = self._heap, len(self._heap)
        while True:
            best = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < n and _key(h[c]) > _key(h[best]):
                    best = c
            if best == i:
                return
            self._swap(i, best)
            i = best

    # ---- operations ----------------------------------------------------
    def insert(self, task):
        """Add a task. O(log n)."""
        if task.task_id in self._pos:
            raise ValueError(f"task {task.task_id} is already in the queue")
        self._heap.append(task)
        self._pos[task.task_id] = len(self._heap) - 1
        self._sift_up(len(self._heap) - 1)

    def peek(self):
        """Return the highest-priority task without removing it. O(1)."""
        if not self._heap:
            raise IndexError("peek from an empty priority queue")
        return self._heap[0]

    def extract_max(self):
        """Remove and return the highest-priority task. O(log n)."""
        if not self._heap:
            raise IndexError("extract_max from an empty priority queue")
        top = self._heap[0]
        self._remove_at(0)
        return top

    def _remove_at(self, i):
        last = len(self._heap) - 1
        task = self._heap[i]
        if i != last:
            self._swap(i, last)
        self._heap.pop()
        del self._pos[task.task_id]
        if i < len(self._heap):
            self._sift_up(i)
            self._sift_down(i)

    def remove(self, task_id):
        """Remove a task by id and return it. O(log n)."""
        i = self._pos[task_id]
        task = self._heap[i]
        self._remove_at(i)
        return task

    def change_priority(self, task_id, new_priority):
        """Set a new priority and move the task to its right place. O(log n)."""
        i = self._pos[task_id]
        task = self._heap[i]
        old = task.priority
        task.priority = new_priority
        if new_priority > old:
            self._sift_up(i)
        elif new_priority < old:
            self._sift_down(i)

    def increase_key(self, task_id, new_priority):
        """Raise a task's priority. O(log n)."""
        if new_priority < self._heap[self._pos[task_id]].priority:
            raise ValueError("new priority is lower than the current one")
        self.change_priority(task_id, new_priority)

    def decrease_key(self, task_id, new_priority):
        """Lower a task's priority. O(log n)."""
        if new_priority > self._heap[self._pos[task_id]].priority:
            raise ValueError("new priority is higher than the current one")
        self.change_priority(task_id, new_priority)

    def is_empty(self):
        return not self._heap

    def __len__(self):
        return len(self._heap)

    def __contains__(self, task_id):
        return task_id in self._pos

    def tasks(self):
        """A copy of the tasks in heap order (not sorted)."""
        return list(self._heap)

    @classmethod
    def heapify(cls, tasks):
        """Build a queue from a list of tasks in O(n) (bottom-up build)."""
        q = cls()
        q._heap = list(tasks)
        q._pos = {t.task_id: i for i, t in enumerate(q._heap)}
        if len(q._pos) != len(q._heap):
            raise ValueError("duplicate task ids")
        for i in range(len(q._heap) // 2 - 1, -1, -1):
            q._sift_down(i)
        return q

    def check_invariant(self):
        """True if the heap property and the index map are both correct."""
        h = self._heap
        ok = all(_key(h[(i - 1) // 2]) >= _key(h[i]) for i in range(1, len(h)))
        return ok and all(self._pos[t.task_id] == i for i, t in enumerate(h))
