import json
import time
import heapq
import argparse
from threading import Thread, Lock
from collections import defaultdict
from datetime import datetime


class Task:
    def __init__(self, id, name, priority, depends_on, duration):
        self.id = id
        self.name = name
        self.priority = priority
        self.depends_on = depends_on
        self.duration = duration
        self.start_time = None
        self.end_time = None


class Scheduler:

    def __init__(self, tasks, workers):
        self.tasks = {t.id: t for t in tasks}
        self.workers = workers
        self.graph = defaultdict(list)
        self.indegree = defaultdict(int)
        self.ready_queue = []
        self.lock = Lock()

    def build_graph(self):

        for task in self.tasks.values():
            self.indegree[task.id] = 0

        for task in self.tasks.values():
            for dep in task.depends_on:
                self.graph[dep].append(task.id)
                self.indegree[task.id] += 1

    def export_graph(self):
        """Export dependency graph in Graphviz DOT format"""

        with open("graph.dot", "w") as f:
            f.write("digraph TaskGraph {\n")

            for task in self.tasks.values():

                if not task.depends_on:
                    f.write(f'    "{task.id}";\n')

                for dep in task.depends_on:
                    f.write(f'    "{dep}" -> "{task.id}";\n')

            f.write("}\n")

        print("Graph exported to graph.dot")

    def detect_cycle(self):

        indegree_copy = self.indegree.copy()
        queue = [tid for tid in indegree_copy if indegree_copy[tid] == 0]

        visited = 0

        while queue:
            node = queue.pop()
            visited += 1

            for neighbor in self.graph[node]:
                indegree_copy[neighbor] -= 1
                if indegree_copy[neighbor] == 0:
                    queue.append(neighbor)

        return visited != len(self.tasks)

    def initialize_ready_tasks(self):

        for tid in self.tasks:
            if self.indegree[tid] == 0:
                task = self.tasks[tid]
                heapq.heappush(self.ready_queue, (task.priority, task.id))

    def log(self, message):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def execute_task(self, task_id):

        task = self.tasks[task_id]

        task.start_time = time.time()
        self.log(f"START {task.id} ({task.name})")

        time.sleep(task.duration / 1000)

        task.end_time = time.time()
        self.log(f"END   {task.id}")

        with self.lock:
            for neighbor in self.graph[task.id]:
                self.indegree[neighbor] -= 1
                if self.indegree[neighbor] == 0:
                    next_task = self.tasks[neighbor]
                    heapq.heappush(self.ready_queue,
                                   (next_task.priority, neighbor))

    def worker(self):

        while True:
            with self.lock:
                if not self.ready_queue:
                    return
                _, task_id = heapq.heappop(self.ready_queue)

            self.execute_task(task_id)

    def compute_critical_path(self):
        """Calculate longest dependency chain"""

        dp = {}
        order = []

        indegree_copy = self.indegree.copy()
        queue = [n for n in indegree_copy if indegree_copy[n] == 0]

        while queue:
            node = queue.pop(0)
            order.append(node)

            for neighbor in self.graph[node]:
                indegree_copy[neighbor] -= 1
                if indegree_copy[neighbor] == 0:
                    queue.append(neighbor)

        for node in order:
            task = self.tasks[node]

            if not task.depends_on:
                dp[node] = task.duration
            else:
                dp[node] = task.duration + max(dp[d] for d in task.depends_on)

        critical_time = max(dp.values())

        print("\nCritical Path Length:", round(critical_time / 1000, 2), "seconds")

    def run(self):

        self.build_graph()

        # Export dependency graph
        self.export_graph()

        if self.detect_cycle():
            print("ERROR: Circular dependency detected")
            return

        self.initialize_ready_tasks()

        start = time.time()

        threads = []

        for _ in range(self.workers):
            t = Thread(target=self.worker)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        end = time.time()

        print("\nExecution Summary")

        for task in self.tasks.values():
            print(task.id,
                  "start:", round(task.start_time - start, 2),
                  "end:", round(task.end_time - start, 2))

        print("\nTotal Time:", round(end - start, 2), "seconds")

        # Critical path analysis
        self.compute_critical_path()


def load_tasks(file):

    with open(file) as f:
        data = json.load(f)

    tasks = []

    for t in data["tasks"]:
        tasks.append(Task(
            t["id"],
            t["name"],
            t["priority"],
            t["depends_on"],
            t["duration_ms"]
        ))

    return tasks


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--file", default="tasks.json")

    args = parser.parse_args()

    tasks = load_tasks(args.file)

    scheduler = Scheduler(tasks, args.workers)

    scheduler.run()