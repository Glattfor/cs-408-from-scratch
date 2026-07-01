"""
Deadlock — resource-allocation graph cycle detection and Banker's algorithm.

Lesson docs: phases/03-operating-systems/05-deadlock/docs/en.md
"""

from __future__ import annotations

from typing import Any


class ResourceAllocationGraph:
    """Single-instance resource deadlock detector.

    The graph contains two kinds of vertices: processes and resources.
    A request edge runs from a process to a resource it is waiting for.
    An assignment edge runs from a resource to the process that holds it.
    """

    def __init__(self) -> None:
        self._processes: set[str] = set()
        self._resources: set[str] = set()
        # request_edges[process] -> set of resources it is waiting for
        self._request_edges: dict[str, set[str]] = {}
        # assignment_edges[resource] -> process that holds it (single instance)
        self._assignment_edges: dict[str, str] = {}

    def add_process(self, name: str) -> None:
        self._processes.add(name)
        self._request_edges.setdefault(name, set())

    def add_resource(self, name: str) -> None:
        self._resources.add(name)

    def request(self, process: str, resource: str) -> None:
        """Record that *process* is waiting for *resource*."""
        if process not in self._processes:
            raise KeyError(f"unknown process {process!r}")
        if resource not in self._resources:
            raise KeyError(f"unknown resource {resource!r}")
        if resource in self._assignment_edges and self._assignment_edges[resource] == process:
            raise ValueError(f"process {process!r} already holds resource {resource!r}")
        self._request_edges.setdefault(process, set()).add(resource)

    def assign(self, process: str, resource: str) -> None:
        """Record that *resource* is currently held by *process*."""
        if process not in self._processes:
            raise KeyError(f"unknown process {process!r}")
        if resource not in self._resources:
            raise KeyError(f"unknown resource {resource!r}")
        if resource in self._assignment_edges:
            raise ValueError(
                f"resource {resource!r} already assigned to {self._assignment_edges[resource]!r}"
            )
        self._assignment_edges[resource] = process
        self._request_edges.setdefault(process, set()).discard(resource)

    def release(self, process: str, resource: str) -> None:
        """Release *resource* from *process*."""
        if self._assignment_edges.get(resource) != process:
            raise ValueError(f"process {process!r} does not hold resource {resource!r}")
        del self._assignment_edges[resource]

    def is_deadlocked(self) -> bool:
        """Return True iff the resource-allocation graph contains a cycle.

        We DFS over a unified vertex set.  From any process we can reach the
        resources it waits for; from any resource we can reach the process that
        holds it.
        """
        visited: set[str] = set()
        rec_stack: set[str] = set()

        def neighbors(vertex: str) -> list[str]:
            if vertex in self._processes:
                return list(self._request_edges.get(vertex, set()))
            # vertex is a resource; the assigned process is the only outgoing edge.
            holder = self._assignment_edges.get(vertex)
            return [holder] if holder is not None else []

        def dfs(vertex: str) -> bool:
            visited.add(vertex)
            rec_stack.add(vertex)
            for nxt in neighbors(vertex):
                if nxt not in visited:
                    if dfs(nxt):
                        return True
                elif nxt in rec_stack:
                    return True
            rec_stack.remove(vertex)
            return False

        for vertex in self._processes | self._resources:
            if vertex not in visited:
                if dfs(vertex):
                    return True
        return False

    def deadlock_cycle(self) -> list[str] | None:
        """Return one cycle if the graph is deadlocked, otherwise None."""
        visited: set[str] = set()
        parent: dict[str, str] = {}

        def neighbors(vertex: str) -> list[str]:
            if vertex in self._processes:
                return list(self._request_edges.get(vertex, set()))
            holder = self._assignment_edges.get(vertex)
            return [holder] if holder is not None else []

        def dfs(start: str) -> list[str] | None:
            stack = [start]
            while stack:
                vertex = stack[-1]
                if vertex not in visited:
                    visited.add(vertex)
                found_unvisited = False
                for nxt in neighbors(vertex):
                    if nxt not in visited:
                        parent[nxt] = vertex
                        stack.append(nxt)
                        found_unvisited = True
                        break
                    if nxt in stack:
                        # Found a back edge; extract the cycle.
                        idx = stack.index(nxt)
                        return stack[idx:] + [nxt]
                if not found_unvisited:
                    stack.pop()
            return None

        for vertex in self._processes | self._resources:
            if vertex not in visited:
                cycle = dfs(vertex)
                if cycle:
                    return cycle
        return None


class UnsafeStateError(Exception):
    """Raised when a request would leave the system in an unsafe state."""


class Banker:
    """Deadlock-avoidance simulator using Dijkstra's Banker's algorithm."""

    def __init__(
        self,
        available: list[int],
        max_demand: list[list[int]],
        allocation: list[list[int]],
    ) -> None:
        if not available:
            raise ValueError("available must contain at least one resource type")
        m = len(available)
        n = len(max_demand)
        if n == 0:
            raise ValueError("there must be at least one process")
        if len(allocation) != n or any(len(row) != m for row in max_demand + allocation):
            raise ValueError("inconsistent matrix dimensions")
        if any(v < 0 for v in available):
            raise ValueError("available values must be non-negative")
        if any(allocation[i][j] > max_demand[i][j] for i in range(n) for j in range(m)):
            raise ValueError("allocation cannot exceed max demand")

        self._available = available[:]
        self._max = [row[:] for row in max_demand]
        self._allocation = [row[:] for row in allocation]
        self._need = [
            [self._max[i][j] - self._allocation[i][j] for j in range(m)]
            for i in range(n)
        ]
        self._num_processes = n
        self._num_resources = m

    @property
    def available(self) -> list[int]:
        return self._available[:]

    @property
    def allocation(self) -> list[list[int]]:
        return [row[:] for row in self._allocation]

    @property
    def need(self) -> list[list[int]]:
        return [row[:] for row in self._need]

    def is_safe(self) -> tuple[bool, list[int]]:
        """Run the safety algorithm and return (safe, safe_sequence)."""
        work = self._available[:]
        finish = [False] * self._num_processes
        sequence: list[int] = []

        while len(sequence) < self._num_processes:
            progressed = False
            for i in range(self._num_processes):
                if finish[i]:
                    continue
                if all(self._need[i][j] <= work[j] for j in range(self._num_resources)):
                    for j in range(self._num_resources):
                        work[j] += self._allocation[i][j]
                    finish[i] = True
                    sequence.append(i)
                    progressed = True
            if not progressed:
                return False, []

        return True, sequence

    def request_resources(self, process: int, request: list[int]) -> list[int]:
        """Grant *request* for *process* if the resulting state remains safe.

        Raises:
            ValueError: for malformed requests.
            UnsafeStateError: if granting the request leaves the system unsafe.
        Returns:
            The safe sequence after granting.
        """
        if not (0 <= process < self._num_processes):
            raise ValueError(f"process index {process} out of range")
        if len(request) != self._num_resources:
            raise ValueError("request length must match number of resource types")
        if any(r < 0 for r in request):
            raise ValueError("request values must be non-negative")
        if any(request[j] > self._need[process][j] for j in range(self._num_resources)):
            raise ValueError("request exceeds maximum claim (Need)")
        if any(request[j] > self._available[j] for j in range(self._num_resources)):
            raise ValueError("request exceeds currently available resources")

        # Tentatively grant.
        for j in range(self._num_resources):
            self._available[j] -= request[j]
            self._allocation[process][j] += request[j]
            self._need[process][j] -= request[j]

        safe, sequence = self.is_safe()
        if not safe:
            # Roll back.
            for j in range(self._num_resources):
                self._available[j] += request[j]
                self._allocation[process][j] -= request[j]
                self._need[process][j] += request[j]
            raise UnsafeStateError(
                f"granting request {request} to P{process} would leave the system unsafe"
            )
        return sequence


def _demo_rag() -> None:
    print("=== Resource-allocation graph demo (single-instance resources) ===")
    rag = ResourceAllocationGraph()
    for p in ("P1", "P2"):
        rag.add_process(p)
    for r in ("R1", "R2"):
        rag.add_resource(r)

    rag.assign("P1", "R1")
    rag.assign("P2", "R2")
    rag.request("P1", "R2")
    rag.request("P2", "R1")
    print(f"Cycle: {rag.deadlock_cycle()}")
    print(f"Deadlocked: {rag.is_deadlocked()}")

    print("\nReleasing P2's hold on R2 and giving it to P1 removes the deadlock.")
    rag.release("P2", "R2")
    rag.assign("P1", "R2")
    print(f"Deadlocked after resolution: {rag.is_deadlocked()}")


def _demo_banker() -> None:
    print("\n=== Banker's algorithm demo (multi-instance resources) ===")
    # Classic textbook example with 5 processes and 3 resource types.
    available = [3, 3, 2]
    max_demand = [
        [7, 5, 3],
        [3, 2, 2],
        [9, 0, 2],
        [2, 2, 2],
        [4, 3, 3],
    ]
    allocation = [
        [0, 1, 0],
        [2, 0, 0],
        [3, 0, 2],
        [2, 1, 1],
        [0, 0, 2],
    ]

    banker = Banker(available, max_demand, allocation)
    safe, sequence = banker.is_safe()
    print(f"Initial state safe: {safe}, safe sequence: {sequence}")

    print("\nP1 requests [1, 0, 2]:")
    try:
        seq = banker.request_resources(1, [1, 0, 2])
        print(f"  Granted. Safe sequence: {seq}")
    except UnsafeStateError as exc:
        print(f"  Denied: {exc}")

    print("\nP0 requests [0, 2, 0]:")
    try:
        seq = banker.request_resources(0, [0, 2, 0])
        print(f"  Granted. Safe sequence: {seq}")
    except UnsafeStateError as exc:
        print(f"  Denied: {exc}")


def main() -> None:
    _demo_rag()
    _demo_banker()


if __name__ == "__main__":
    main()
