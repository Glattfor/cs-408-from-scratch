# Deadlock

> When every process in a group is waiting for a resource held by another process in the same group, the system can stand still forever.

**Type:** Build
**Languages:** Python
**Prerequisites:** Processes and Threads, Synchronization
**Time:** ~60 minutes

## Learning Objectives

- State the four necessary conditions for deadlock and explain why all four must hold simultaneously.
- Detect deadlock by finding cycles in a single-instance resource-allocation graph.
- Implement the Banker's algorithm to decide whether a resource request keeps the system in a safe state.
- Contrast deadlock prevention, avoidance, detection, and recovery strategies.
- Recognize 408-exam patterns that ask you to prove safety or identify a deadlock cycle.

## The Problem

In a multiprogrammed system, processes compete for resources such as CPU cores, memory frames, printers, locks, or semaphores.  A process normally follows this sequence:

1. Request a resource.
2. Use the resource.
3. Release the resource.

Deadlock occurs when a set of processes is stuck because each process holds at least one resource and is waiting for another resource held by a process in the same set.  No process can proceed, no resource is released, and the wait is indefinite unless the operating system intervenes.

A classic textbook example uses two processes and two tape drives:

- Process `P1` holds tape drive `T1` and waits for tape drive `T2`.
- Process `P2` holds tape drive `T2` and waits for tape drive `T1`.

Neither process can finish, so neither tape drive is ever released.

## Concept

### Four necessary conditions

For deadlock to occur, all four of the following must hold at the same time:

1. **Mutual exclusion:** at least one resource is non-shareable; only one process can hold it at a time.
2. **Hold and wait:** a process holds at least one resource while waiting for additional resources.
3. **No preemption:** resources cannot be forcibly taken away from a process; they must be released voluntarily.
4. **Circular wait:** there is a circular chain of processes such that each process waits for a resource held by the next process in the chain.

Preventing deadlock means breaking at least one of these conditions.  Avoidance means keeping the system in a state that cannot deadlock.  Detection means looking for the circular wait after it has formed.  Recovery means breaking the deadlock once it is found.

### Resource-allocation graph

For resources with a single instance each, a directed graph is sufficient:

- **Request edge:** process `Pi` → resource `Rj` means `Pi` is waiting for `Rj`.
- **Assignment edge:** resource `Rj` → process `Pi` means `Rj` is currently held by `Pi`.

Deadlock exists if and only if the graph contains a cycle.

```mermaid
flowchart LR
    subgraph "Processes"
        P1["P1"]
        P2["P2"]
    end
    subgraph "Resources"
        R1["R1"]
        R2["R2"]
    end
    R1 --> P1
    R2 --> P2
    P1 --> R2
    P2 --> R1
```

When resources have multiple identical instances, a cycle is necessary but not sufficient for deadlock.  The more powerful tool is the Banker's algorithm.

### Banker's algorithm

The Banker's algorithm, due to Dijkstra, is a deadlock-avoidance strategy for multiple instances of each resource type.  It answers the question: "If I grant this request, will the system still be able to finish every process?"

The system tracks, for each process:

- `Max`: maximum demand of each resource type.
- `Allocation`: resources currently held.
- `Need = Max - Allocation`: resources still required.

Globally, the system tracks:

- `Available`: resources not currently allocated.

A state is **safe** if there exists a sequence of all processes (a *safe sequence*) such that each process can finish with the currently available resources plus the resources held by all previously finished processes.

The safety algorithm repeatedly searches for a process whose `Need` is less than or equal to the current `Available`.  When such a process is found, it is assumed to finish and release its allocation, increasing `Available`.  If every process can finish, the state is safe.

### Handling strategies

| Strategy      | When it acts            | Key idea                                       | Drawback                                     |
|---------------|-------------------------|------------------------------------------------|----------------------------------------------|
| Prevention    | Design time             | Break one of the four necessary conditions     | May underutilize resources or force delays   |
| Avoidance     | Run time, before grant  | Keep the system in a safe state                | Requires advance knowledge of maximum needs  |
| Detection     | Run time, periodically  | Look for cycles / unsafe resource states       | Deadlock may already hurt throughput         |
| Recovery      | After detection         | Kill processes or preempt resources            | May lose work or violate correctness         |

## Build It

Open [`code/main.py`](../code/main.py).  It contains two from-scratch simulators:

- `ResourceAllocationGraph`: builds a graph of processes, resources, assignment edges, and request edges, then detects cycles using depth-first search to identify deadlock for single-instance resources.
- `Banker`: stores `Allocation`, `Max`, and `Available` matrices, computes `Need`, runs the safety algorithm, and evaluates individual resource requests.

Study the implementations side by side.  The graph solution is elegant but only works when every resource has exactly one instance.  The Banker's algorithm works for multiple instances but requires every process to declare its maximum demand in advance.

## Use It

Run the demo:

```bash
cd phases/03-operating-systems/05-deadlock/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Experiment with the parameters:

- Add a third process and a third resource to the allocation graph and watch the cycle disappear when one request is released.
- Change `Available` in the Banker's demo so the state becomes unsafe and the algorithm refuses a request.
- Try a request that exceeds `Need` or `Max` and confirm it is rejected.

## Complexity Analysis

| Algorithm                     | Input size                                   | Time                 | Notes                                              |
|-------------------------------|----------------------------------------------|----------------------|----------------------------------------------------|
| Cycle detection (RAG)         | `V` vertices, `E` edges                      | `O(V + E)`           | DFS over the combined process/resource graph       |
| Banker's safety algorithm     | `n` processes, `m` resource types            | `O(n² × m)`          | Each scan is `O(n × m)`; at most `n` iterations    |
| Banker's request handling     | `n` processes, `m` resource types            | `O(n² × m)`          | Same as safety check after tentatively granting    |

For 408-style problems, the matrices are small enough that you can trace the safety algorithm by hand.  The key is to always finish one process completely before moving to the next and to release its allocation back to `Available`.

## Exam Notes

- **Four conditions:** mutual exclusion, hold-and-wait, no preemption, circular wait.  A deadlock question often asks which condition is violated by a proposed solution.
- **Single-instance resources:** deadlock ⟺ cycle in the resource-allocation graph.  Trace request and assignment edges carefully; direction matters.
- **Multi-instance resources:** a cycle does not guarantee deadlock.  Use the Banker's algorithm to decide safety.
- **Safe vs unsafe:** a safe state guarantees no deadlock; an unsafe state may or may not deadlock.  Banker's algorithm refuses requests that lead to unsafe states.
- **Request rejection rules:** reject any request where `Request > Need` (process asked for more than it declared) or `Request > Available` (not enough free resources right now).
- **Recovery choices:** process termination (kill the fewest or least critical processes) or resource preemption (roll back a process to a checkpoint and restart it).
- **Common trap:** `Need[i][j] = Max[i][j] - Allocation[i][j]`.  Do not confuse `Allocation` with `Available` when checking the safety condition.
