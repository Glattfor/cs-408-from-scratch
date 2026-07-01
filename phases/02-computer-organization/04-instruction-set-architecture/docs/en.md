# Instruction Set Architecture

> The contract between hardware and software: a small set of bit patterns that tells a processor exactly what to do.

**Type:** Build
**Languages:** Python
**Prerequisites:** Number Systems and Representation, Boolean Algebra and Logic Gates, Combinational and Sequential Circuits
**Time:** ~75 minutes

## Learning Objectives

- Decode a 32-bit machine word into R-type, I-type, and J-type instruction fields.
- Explain how register, immediate, base+offset, PC-relative, and pseudo-direct addressing modes compute operands.
- Assemble a small MIPS-like program and simulate its fetch-decode-execute cycle from scratch.
- Contrast CISC and RISC design philosophies and connect them to x86 and MIPS.
- Calculate branch offsets, jump targets, and immediate ranges for 408-style ISA questions.

## The Problem

A processor is just a state machine that fetches bit patterns from memory and interprets them as commands: add two registers, load a word from RAM, jump to a label. The **instruction set architecture (ISA)** is the precise dictionary those bit patterns obey. It hides the gates and flip-flops underneath while exposing everything a compiler or programmer needs to know.

In 408 you are often given a short assembly snippet and asked:

- What is the machine code in hex?
- What is the effective address of a `lw` or `sw`?
- How far can a branch or jump reach?
- Is this design CISC or RISC, and why?

These questions are mechanical once you can read the format and compute the addresses by hand. This lesson makes that mechanics concrete by building a minimal assembler and simulator in Python.

## Concept

### Instruction formats

A 32-bit MIPS-like word is split into fixed fields. The opcode usually decides the format.

```mermaid
flowchart LR
    subgraph "R-type (add, sub, and, or, sll)"
        R0["opcode 6"] --- R1["rs 5"] --- R2["rt 5"] --- R3["rd 5"] --- R4["shamt 5"] --- R5["funct 6"]
    end
    subgraph "I-type (addi, lw, sw, beq, bne)"
        I0["opcode 6"] --- I1["rs 5"] --- I2["rt 5"] --- I3["imm 16"]
    end
    subgraph "J-type (j, jal)"
        J0["opcode 6"] --- J1["address 26"]
    end
```

- **R-type** uses three register specifiers and a 6-bit `funct` field; the opcode is `000000`.
- **I-type** uses two registers and a 16-bit immediate.
- **J-type** uses a 26-bit word address; the upper 4 bits come from the next PC.

### Addressing modes

| Mode | Where the operand comes from | Example |
|------|------------------------------|---------|
| Register | The value is inside a register | `add $t0, $t1, $t2` |
| Immediate | A constant encoded in the instruction | `addi $t0, $t1, 5` |
| Base + offset | `MEM[base_register + sign_extended(offset)]` | `lw $t0, 4($sp)` |
| PC-relative | `target = PC + 4 + sign_extended(imm) × 4` | `beq $t0, $t1, loop` |
| Pseudo-direct | `target = (PC + 4)[31:28] || (addr << 2)` | `j loop` |

The 16-bit immediate is **sign-extended** to 32 bits before arithmetic or address calculation, so negative constants and backward branches work naturally.

### CISC vs RISC

| Property | CISC (x86-like) | RISC (MIPS-like) |
|----------|----------------|------------------|
| Instruction size | Variable | Fixed (32 bits here) |
| Instruction count per task | Fewer | More |
| Memory access | Allowed inside arithmetic instructions | Only via explicit `lw`/`sw` |
| Registers | Fewer | More (32) |
| Decoder complexity | Higher | Lower |
| Pipeline friendliness | Lower | Higher |

408 often tests the trade-off: CISC tries to shrink code size and instruction count; RISC simplifies hardware and enables pipelining.

### The execution cycle

```mermaid
flowchart LR
    Fetch["Fetch word at PC"] --> Decode["Decode fields"]
    Decode --> Execute["Execute / calculate address"]
    Execute --> Writeback["Writeback / memory access"]
    Writeback --> UpdatePC["PC = next address"]
    UpdatePC --> Fetch
```

On every cycle the processor reads one instruction, interprets its fields, performs the operation, and updates the program counter. Branches and jumps change the next PC.

## Build It

Open `code/main.py`. It implements a tiny MIPS-like ISA from scratch:

- `encode_r`, `encode_i`, `encode_j`: pack fields into a 32-bit word with range checks.
- `decode` / `disassemble`: split a word back into fields and human-readable text.
- `assemble`: a two-pass assembler that accepts labels, registers by name, and comments.
- `TinyMIPS`: a register file, word-addressed memory, and a fetch-decode-execute loop.

Key details to study:

- **Two-pass assembly:** the first pass records label addresses; the second pass resolves branch offsets and jump targets.
- **Sign extension:** negative immediates are stored as 16-bit two's-complement and sign-extended during decode.
- **Register zero:** writes to `$zero` are silently discarded, matching real MIPS behavior.
- **Alignment:** the simulator rejects unaligned word addresses because real MIPS requires word alignment.

## Use It

Run the demo:

```bash
cd phases/02-computer-organization/04-instruction-set-architecture/code
python3 main.py
```

Then run the tests:

```bash
python3 -m unittest discover tests -v
```

The demo assembles a program that computes `1 + 2 + 3 + 4 + 5`, stores the result in memory, and prints every machine word in hex alongside its disassembly.

Try a 408-style drill: for the snippet below, what is the 16-bit signed branch offset in words?

```text
loop: add  $t1, $t1, $t0
      addi $t0, $t0, -1
      beq  $t0, $zero, done
      j    loop
done:
```

If `loop` is at byte address `0` and `done` is at byte address `16`, the `beq` is at byte address `8`. Its target is `16`, so the offset is `(16 - (8 + 4)) / 4 = 1`. The simulator computes exactly this.

## Complexity Analysis

| Operation | Time | Space | Notes |
|-----------|------|-------|-------|
| Encode one instruction | O(1) | O(1) | Bit packing on fixed-width fields. |
| Assemble n instructions | O(n) | O(n) | Two passes over the source. |
| Decode one instruction | O(1) | O(1) | Field extraction with masks. |
| Execute one instruction | O(1) | O(1) | Constant work in the datapath. |
| Run a program of k steps | O(k) | O(1) | Excluding memory used by the program itself. |

The simplicity of fixed-format RISC instructions is what makes each step constant time.

## Exam Notes

- **Branch offset is in words**, not bytes. Compute `(target - (PC + 4)) / 4`, then check it fits in a signed 16-bit integer (`-32768` to `32767`).
- **Jump target is pseudo-direct:** the high 4 bits of `PC + 4` are preserved and concatenated with `addr << 2`. This means a `j` cannot leave the current 256 MB region.
- **`$zero` is hard-wired to 0.** Any instruction that writes to register 0 has no effect.
- **Immediates are sign-extended** before addition or address calculation. `addi $t0, $zero, -1` sets `$t0` to `0xFFFFFFFF`.
- **CISC vs RISC trap:** CISC can have memory operands inside arithmetic instructions; RISC keeps load/store separate. Watch for questions that ask whether a design is load-store architecture.
