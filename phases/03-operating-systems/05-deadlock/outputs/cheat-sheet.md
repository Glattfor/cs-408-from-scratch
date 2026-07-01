# Deadlock Cheat Sheet

## Four necessary conditions

All four must hold simultaneously for deadlock to occur.  Break any one to prevent it.

| Condition           | Meaning                                           | Prevention idea                                |
|---------------------|---------------------------------------------------|------------------------------------------------|
| Mutual exclusion    | Resource is non-shareable                         | Make resource shareable (e.g., read-only)      |
| Hold and wait       | Process holds resources while waiting for more    | Request all resources at once; wait if any fail |
| No preemption       | Resources cannot be forcibly reclaimed            | Preempt and rollback if a request cannot be met |
| Circular wait       | Circular chain of waiting processes               | Impose a total ordering on resource types      |

## Single-instance resources: resource-allocation graph

- **Request edge:** `Pi → Rj` (process waits for resource)
- **Assignment edge:** `Rj → Pi` (resource held by process)
- **Deadlock ⟺ cycle exists** in the graph.

## Multi-instance resources: Banker's algorithm

Matrices (n processes × m resource types):

- `Max[i][j]` — maximum demand of process i for resource j.
- `Allocation[i][j]` — currently held by process i.
- `Need[i][j] = Max[i][j] - Allocation[i][j]` — still needed.
- `Available[j]` — free instances of resource j.

### Safety algorithm

```text
Work = Available
Finish = [False] * n
while progress:
    find i such that Finish[i] == False and Need[i] <= Work
    if found:
        Work = Work + Allocation[i]
        Finish[i] = True
        record i in safe sequence
    else:
        break
safe iff all Finish[i] == True
```

### Request algorithm

```text
if Request[i] > Need[i]: error (exceeds maximum claim)
if Request[i] > Available: block (must wait)
tentatively grant:
    Available  = Available - Request[i]
    Allocation[i] = Allocation[i] + Request[i]
    Need[i]    = Need[i] - Request[i]
run safety algorithm
if unsafe: roll back the tentative grant
```

## Handling strategies

| Strategy   | Idea                                              | Cost / requirement                              |
|------------|---------------------------------------------------|-------------------------------------------------|
| Prevention | Break one of the four conditions                  | May lower utilization or complicate programming |
| Avoidance  | Keep system in a safe state (Banker's)            | Requires advance `Max` knowledge                |
| Detection  | Periodically check for cycles / unsafe states     | Deadlock may persist until detected             |
| Recovery   | Kill processes or preempt resources               | May lose work or need rollback support          |

## 408 exam traps

- **Single-instance deadlock ⟺ cycle.** Multi-instance deadlock needs more than a cycle; use Banker's algorithm.
- **Safe ≠ deadlock-free.** An unsafe state may not be deadlocked yet, but it cannot guarantee avoidance.
- **`Need = Max - Allocation`**, not `Max - Available`.
- **Offset / bounds:** when checking `Need[i] <= Work`, compare every resource type, not just one.
- **Request > Need** is a programming error (exceeds declared maximum); **Request > Available** just means the process must wait.
- **Recovery:** killing the process with the fewest resources held or the lowest priority is a common heuristic, not a rule.
