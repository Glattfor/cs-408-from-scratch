# CPU Scheduling Cheat Sheet

## Formulas

- `Turnaround time (TAT) = Completion time − Arrival time`
- `Waiting time (WT) = TAT − Burst time`
- `Response time = First CPU allocation − Arrival time`
- `Average X = (sum of X for all processes) / number of processes`

## Algorithms

| Algorithm | Type | Selection rule | 408 trap |
|-----------|------|----------------|----------|
| FCFS | Non-preemptive | Arrival order | Convoy effect; long first job delays everyone |
| SJF | Non-preemptive | Shortest burst | Starves long jobs; needs future burst time |
| SRTF | Preemptive | Shortest remaining time | Re-evaluate at every arrival event |
| Round Robin | Preemptive | Time quantum q | Large q → FCFS; tiny q → high context-switch overhead |
| Priority | Non-preemptive (usually) | Highest priority (smallest number) | Starvation; aging fixes it |
| Multilevel queue | Non-preemptive across queues | Serve highest queue first | Jobs do **not** move queues in plain MLQ |

## Response vs turnaround

- Optimize **response time** for interactive systems.
- Optimize **turnaround time** for batch throughput.

## Tie-breaking

When two jobs tie on the selection key, use:

1. Earlier arrival time.
2. Lower process ID (or the order given in the problem).

## Common 408 wording

- "Shortest job first" without "preemptive" → assume **SJF**.
- "Shortest remaining time" or "shortest next" → **SRTF**.
- "Each process gets a time slice" → **Round Robin**.
- "System processes always run before user processes" → **multilevel queue**.
- "Aging prevents starvation" → used with priority or SJF.
