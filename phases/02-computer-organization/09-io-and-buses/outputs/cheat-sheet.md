# I/O and Buses Cheat Sheet

## Three I/O mechanisms

| Mechanism | Who moves data | CPU overhead | Best for |
|-----------|----------------|--------------|----------|
| Polling | CPU | High (busy-wait) | Fast, predictable devices; idle CPU |
| Interrupts | CPU (via ISR) | Medium (per-transfer ISR) | Slow, infrequent devices |
| DMA | DMA controller | Low (setup + completion IRQ) | Block transfers (disk, network) |

## Bus groups

- **Address bus:** selects memory location or device register.
- **Data bus:** carries the value being transferred.
- **Control bus:** read/write, memory/IO, interrupt, bus request/grant, clock.

## Key terms

- **IRQ:** Interrupt ReQuest line from device to CPU.
- **ISR:** Interrupt Service Routine; saves context, handles device, restores context.
- **Bus master:** component currently controlling the bus.
- **Bus arbitration:** selecting which master drives the bus next.
- **Cycle stealing:** DMA uses spare bus cycles without fully monopolizing the bus.
- **MMIO:** Memory-Mapped I/O; device registers appear at ordinary memory addresses.
- **PMIO:** Port-Mapped I/O; special `IN`/`OUT` instructions access device registers.

## DMA controller registers

- Source address / device select
- Destination memory address
- Transfer count
- Control/status (start, done, error)

## 408 exam traps

- **Polling wastes CPU cycles, not bus cycles.** The bus is still used on every status read.
- **DMA reduces CPU overhead, not bus traffic.** It may actually increase bus utilization.
- **Interrupts still need the CPU to move every byte.** They only remove the busy-wait loop.
- **Context-switch cost** is a hidden CPU cycle cost of interrupts.
- **DMA requires bus mastering.** Without it, the controller cannot drive address/data lines.
- **Memory-mapped vs port-mapped I/O:** know which architecture uses `IN`/`OUT` and which uses regular loads/stores.
