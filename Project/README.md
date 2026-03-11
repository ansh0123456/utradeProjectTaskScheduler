# Concurrent Task Execution Engine

This project implements a **concurrent task scheduler** that executes tasks while respecting **dependencies, priorities, and resource limits**.
It simulates a simplified **build system / job orchestration engine**, similar to tools like Make or Airflow.

Tasks are defined in a JSON file and executed using a configurable **worker thread pool**.

---

## Overview

Each task contains:

* **id** – unique identifier
* **name** – task description
* **priority** – lower number means higher priority
* **depends_on** – list of tasks that must finish first
* **duration_ms** – simulated execution time

The scheduler ensures:

* Tasks only start after their dependencies complete
* Ready tasks are executed based on priority
* Multiple tasks can run concurrently depending on the worker limit

---

## Architecture

The system works in four main stages:

1. **Graph Construction**
   Tasks and dependencies form a **Directed Acyclic Graph (DAG)**.

2. **Cycle Detection**
   Before execution, the scheduler checks for circular dependencies using **Kahn’s algorithm**.

3. **Priority-Based Scheduling**
   Tasks ready to run are stored in a **priority queue**, ensuring higher priority tasks are executed first.

4. **Concurrent Execution**
   A pool of worker threads processes tasks in parallel while respecting dependency constraints.

---

## Critical Path Analysis

The scheduler also computes the **critical path**, which represents the longest dependency chain in the task graph.

This value indicates the **minimum theoretical execution time** of the workflow.

Example dependency chain:

```
A → C → D
```

If the durations are:

```
A = 2s  
C = 3s  
D = 1s
```

The critical path length is **6 seconds**.

---

## Graph Visualization

For debugging and visualization, the dependency DAG is exported as a **Graphviz DOT file**.

```
graph.dot
```

This file can be converted into a visual graph:

```
dot -Tpng graph.dot -o graph.png
```

---

## Running the Scheduler

Run the scheduler with the default configuration:

```
python3 scheduler.py
```

Specify the number of worker threads:

```
python3 scheduler.py --workers 4
```

---

## Example Output

```
START A (Compile Core)
START B (Compile Utils)
END B
END A
START C (Run Tests)
END C
START D (Package Build)
END D

Execution Summary
A start: 0.0 end: 2.01
B start: 0.0 end: 1.51
C start: 2.01 end: 5.01
D start: 5.01 end: 6.01

Total Time: 6.01 seconds
Critical Path Length: 6.0 seconds
```

---

## Key Concepts Demonstrated

* Dependency resolution using DAGs
* Topological sorting and cycle detection
* Priority-based task scheduling
* Concurrent execution with worker pools
* Critical path analysis

---

## Possible Extensions

This system can be extended with features commonly used in production orchestrators:

* task retries and failure handling
* downstream task cancellation
* distributed workers
* resource-aware scheduling
* monitoring dashboards

---

## Author

Ansh Taneja
