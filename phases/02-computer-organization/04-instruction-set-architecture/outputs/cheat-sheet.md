# Instruction Set Architecture Cheat Sheet

## MIPS-like 32-bit instruction formats

| Type | Layout (bits) | Use |
|------|---------------|-----|
| R | `opcode 6 | rs 5 | rt 5 | rd 5 | shamt 5 | funct 6` | register-register ALU |
| I | `opcode 6 | rs 5 | rt 5 | imm 16` | immediate, load/store, branch |
| J | `opcode 6 | address 26` | jump |

## Addressing-mode formulas

| Mode | Effective operand / target |
|------|----------------------------|
| Register | `R[rd] = R[rs] op R[rt]` |
| Immediate | `imm` is sign-extended to 32 bits first |
| Base + offset | `address = R[base] + sign_ext16(offset)` |
| PC-relative | `target = PC + 4 + sign_ext16(imm) × 4` |
| Pseudo-direct | `target = (PC + 4)[31:28] || (addr << 2)` |

## Important ranges

- 16-bit signed immediate: **-32768 … 32767**
- 26-bit jump word address: **0 … 2^26 - 1** → byte offset within a **256 MB** region
- Branch offset in words: fits in signed 16 bits

## CISC vs RISC

| CISC | RISC |
|------|------|
| Variable instruction length | Fixed instruction length |
| Memory operands in ALU ops | Load/store architecture |
| Fewer registers | More registers (e.g., 32) |
| Complex decoder | Simpler, pipeline-friendly decoder |
| x86 | MIPS, RISC-V, ARM (modern) |

## 408 exam traps

- **Branch offset is in words**, not bytes. Divide the byte difference by 4.
- **Branches are relative to PC + 4**, not PC.
- **Jump cannot change the upper 4 bits** of the address; it stays inside the same 256 MB region.
- **`$zero` / `$0` is hard-wired to 0.** Writes to it are discarded.
- **Immediates are sign-extended.** `addi $t0, $zero, -1` yields `0xFFFFFFFF`.
- **Word addresses must be aligned** to multiples of 4 in MIPS-like ISAs.
- **R-type opcode is 0x00; the real operation is in `funct`.**
