# Synchronization Cheat Sheet

## Primitives

| Primitive | Use | 408 mnemonic |
|-----------|-----|--------------|
| Mutex | One thread in critical section | `acquire`/`release`, owner-only release |
| Binary semaphore | Mutex-like but no owner | `wait`/`signal`, value 0 or 1 |
| Counting semaphore | Limit N threads / resource slots | `wait` decrements, `signal` increments |
| Reader-writer lock | Many readers or one writer | Writer-preferring avoids writer starvation |

## Critical-section requirements

1. **Mutual exclusion** — at most one thread inside.
2. **Progress** — selection cannot be postponed forever.
3. **Bounded waiting** — every requester eventually enters.

## Producer-consumer invariants

- `mutex` protects the buffer.
- `empty` = free slots (init = buffer size).
- `full` = filled slots (init = 0).

```text
Producer: wait(empty) → acquire(mutex) → append → release(mutex) → signal(full)
Consumer: wait(full)  → acquire(mutex) → remove → release(mutex) → signal(empty)
```

**Trap:** reversing `wait(empty/full)` and `acquire(mutex)` causes deadlock on a full or empty buffer.

## Reader-writer lock (writer-preferring)

- `acquire_read`: allowed when `writer == False` and `waiting_writers` is empty.
- `acquire_write`: allowed when `readers == 0` and `writer == False`.
- On write release: prefer waiting writers, then waiting readers.

**Trap:** reader-preferring locks can starve writers; the 408 question usually specifies which variant to use.

## Race-condition trace rule

For `load–inc–store` on a shared counter by two threads:

- Unsafe: final value can be 1 or 2.
- Safe (mutex around whole sequence): final value is always 2.

## Common exam traps

- A semaphore initialized to 1 is not a true mutex unless ownership/release rules are enforced by convention.
- `signal` on a semaphore with waiters does not increment the value; it hands the slot to a waiter.
- Releasing a mutex you did not acquire is undefined behavior on most systems.
- Readers can deadlock with writers if writers are never allowed in; specify preference policy explicitly.
