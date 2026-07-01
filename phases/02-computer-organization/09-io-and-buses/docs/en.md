# I/O and Buses

> The CPU, memory, and devices must talk; this lesson builds the three ways they coordinate—polling, interrupts, and DMA—and the bus that carries every transaction.

**Type:** Build
**Languages:** Python
**Prerequisites:** CPU Datapath and Control, Memory Hierarchy, Cache Memory
**Time:** ~60 minutes

## Learning Objectives

- Contrast programmed I/O, interrupt-driven I/O, and DMA at the cycle level.
- Simulate a shared system bus with address, data, and control lines.
- Explain why interrupts save CPU time compared with polling yet still consume per-transfer CPU cycles.
- Identify when DMA is preferable and what hardware it requires beyond a plain CPU.
- Translate between simulation metrics and 408 exam statements about I/O efficiency.

## The Problem

A disk controller finishes a read and has one byte ready for the CPU.  How should the CPU learn about it?

- **Polling:** The CPU keeps asking, "Are you ready yet?"  Simple, but the CPU burns cycles even when the device is idle.
- **Interrupts:** The device taps the CPU on the shoulder when ready.  The CPU runs an interrupt service routine (ISR) for every byte.
- **DMA:** A dedicated controller moves the byte directly into memory while the CPU does unrelated work; the CPU is interrupted only when the whole block is done.

Each choice trades hardware complexity, CPU overhead, latency, and throughput.  A 408 exam often describes a scenario and asks which mechanism fits best, or it asks you to count bus transactions or CPU cycles.

## Concept

### The system bus

A system bus connects CPU, memory, and I/O devices.  At minimum it has three groups of lines:

- **Address lines:** which location (memory or device register) is being accessed.
- **Data lines:** the value being read or written.
- **Control lines:** read/write, memory/IO, interrupt request, bus grant, clock.

```mermaid
flowchart LR
    CPU["CPU"] --- AB["Address bus"]
    CPU --- DB["Data bus"]
    CPU --- CB["Control bus"]
    AB --- MEM["Memory"]
    DB --- MEM
    CB --- MEM
    AB --- IO["I/O device"]
    DB --- IO
    CB --- IO
    DMA["DMA controller"] --- AB
    DMA --- DB
    DMA --- CB
```

A bus transaction has a master (who initiates) and usually a slave (who responds).  The CPU is the master for normal reads and writes; the DMA controller becomes bus master during a DMA transfer.

### Polling

The CPU repeatedly reads the device's status register until it sees READY, then reads the data register.  Every wait loop iteration is a wasted CPU cycle.

```mermaid
sequenceDiagram
    participant CPU
    participant Device
    loop until ready
        CPU->>Device: READ status
        Device-->>CPU: BUSY
    end
    CPU->>Device: READ data
    Device-->>CPU: byte
```

### Interrupt-driven I/O

After starting a device, the CPU continues useful work.  When the device finishes, it raises an interrupt request (IRQ).  The CPU finishes its current instruction, saves context, and jumps to the ISR, which reads the byte and acknowledges the interrupt.

```mermaid
sequenceDiagram
    participant CPU
    participant Device
    CPU->>Device: start
    Note over CPU: foreground work
    Device-->>CPU: IRQ
    CPU->>Device: acknowledge
    CPU->>Device: READ data
    Device-->>CPU: byte
    Note over CPU: return to foreground
```

### DMA

The CPU programs the DMA controller with source device, destination memory address, and byte count.  The DMA controller requests the bus, becomes master, and moves each byte.  Only after the entire block does it interrupt the CPU.

```mermaid
sequenceDiagram
    participant CPU
    participant DMA
    participant Device
    participant Memory
    CPU->>DMA: configure src/dev dst/addr count
    CPU->>Device: start first byte
    loop per byte
        DMA->>Device: request data
        Device-->>DMA: byte
        DMA->>Memory: WRITE byte
    end
    DMA-->>CPU: IRQ (done)
```

## Build It

Open `code/main.py`.  It contains a from-scratch simulation of the three I/O mechanisms:

- `SimpleMemory`: byte-addressable RAM.
- `IODevice`: a generic device with a status register, data register, and configurable latency.
- `CPU`: supports polling, interrupt handlers, and DMA setup.
- `DMAController`: takes over the bus and moves bytes directly into memory.
- `simulate_polling`, `simulate_interrupts`, `simulate_dma`: run the same transfer three ways and report CPU cycles.

Key implementation details:

- **Polling:** `CPU.poll_and_read` busy-waits on `device.status` and counts every loop iteration as a CPU cycle.
- **Interrupts:** `CPU.check_interrupts` invokes the ISR only when the device's interrupt line is raised; the ISR reads the byte and stores it.
- **DMA:** `DMAController.tick` advances the transfer autonomously; the CPU pays only the setup cycle.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/09-io-and-buses/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

Experiment with the parameters:

- Increase `latency` in `IODevice` and watch polling waste proportionally more CPU cycles.
- Increase the payload size and confirm that DMA's CPU overhead stays flat at one setup cycle.
- Compare total elapsed cycles: DMA and polling may be similar in elapsed time, but DMA frees the CPU to do other work.

## Complexity Analysis

For a transfer of `n` bytes with per-byte device latency `L`:

| Mechanism        | CPU cycles spent on I/O | Total elapsed cycles (approx) | Bus masters |
|------------------|-------------------------|-------------------------------|-------------|
| Polling          | `n * (L + 1)`           | `n * (L + 1)`                 | CPU only    |
| Interrupts       | `n * O(1)` ISR work     | `n * max(L, foreground work)` | CPU only    |
| DMA              | `O(1)` setup + final IRQ| `n * (DMA cycle + L)`         | DMA + CPU   |

Polling consumes the most CPU cycles because the processor spins.  Interrupts remove the spinning but still context-switch for every byte.  DMA amortizes CPU involvement across the entire block, which is essential for high-throughput devices like disks and network interfaces.

## Exam Notes

- **Polling vs interrupts:** Polling is appropriate when the CPU has nothing else to do or when device latency is known and very short.  Interrupts are better when the device is slow and CPU time is valuable.
- **Interrupt overhead:** Every interrupt costs cycles to save/restore context and run the ISR.  For high data rates, per-byte interrupts can still waste significant CPU time.
- **DMA requirements:** A DMA controller needs its own bus-mastering capability, an address register, a count register, and usually an interrupt line to tell the CPU when the transfer completes.
- **Bus arbitration:** When both CPU and DMA want the bus, an arbiter grants control.  Cycle stealing means DMA uses spare bus cycles without fully blocking the CPU.
- **I/O instructions:** On x86-like architectures, `IN` and `OUT` use a separate I/O address space; memory-mapped I/O uses ordinary load/store instructions to device registers.
- **Common trap:** DMA reduces CPU involvement, not total bus traffic.  In fact, DMA can increase bus utilization because the controller moves data as fast as the device allows.
