# Experiment 17: L3-Paged 504M Cortical Bank & Self-Verifying RUP Silicon (3-Chip Organism)

*([Česká verze: `README.cs.md`](README.cs.md))*

> **Three physical silicon architectures (`x86-64 AVX` + `RISC-V RV32I` + `Xtensa LX106`) operating as one zero-OS organism — with zero TCP/IP, zero Z3 inside the trusted computing base, and zero flash/eFuse writes.**

This experiment combines the findings from [`05-from-physics/geometry/radix/`](../05-from-physics/geometry/radix/README.md), [`06-polymorphic-device/`](../06-polymorphic-device/README.md), [`08-proof-carrying-silicon/`](../08-proof-carrying-silicon/README.md), [`12-overnight-verdict/`](../12-overnight-verdict/AUDIT.md), [`14-state-geometry/`](../14-state-geometry/README.md), and [`15-zero-os-x86-datacenter/`](../15-zero-os-x86-datacenter/README.md) into a single live 3-chip pipeline on the Mac mini bench:

1. **Part 1 — L3-Paged 64-Column Cortical Bank on Zero-OS Bare Metal (`Lenovo M92p`, `i5-3470T`, `504.3M` params):**
   - Instead of streaming a monolithic model across the DDR3 memory wall (`761.74 pJ/B` in Experiment 15A) on every token, physical DDR3 (`141.05 MiB` out of `4 GiB` RAM, `47x` larger than L3) holds a bank of **64 specialist `atg-radix` (`5 trits/byte`, $3^5 = 243 \le 256$) BitNet b1.58 cortical columns** (`64 × 2,311,040 B = 64 × 7.88M = 504.3M` ternary + int8 parameters).
   - An active `2.204 MiB` specialist column is paged from cold DDR3 into the **`3 MiB` L3 working slot** via unrolled 256-bit AVX `vmovaps` loads/stores (`OP_CORTICAL_PAGE_IN = 20`, ~`150-190 us`, ~`1.8 mJ` RAPL) and then streams tokens **100% inside L3** (`OP_L3_BENCH = 21` / `OP_LLM_BURST = 15`), directly benchmarked on silicon against per-token cold-DDR3 thrashing across the 64-slot vault (`OP_THRASH_BENCH = 22`).
2. **Part 2 — On-Chip Ring-0 RV32I Symbolic Bit-Blaster & RUP UNSAT Proof Gate (`Zero-Z3 TCB`):**
   - In Experiment 08, the Z3 SMT verifier ran on the host Mac (~50 MB C++ binary outside silicon). Here, we embed a deterministic 32-bit RISC-V (`RV32I`) symbolic DAG bit-blaster (with structural CSE gate hashing) and a 2-watched-literal **Reverse Unit Propagation (RUP)** UNSAT proof checker **directly inside the 52.38 KiB Zero-OS Ring-0 kernel on M92p** ([`rv32i_rup_gate.h`](payloads/rv32i_rup_gate.h)).
   - M92p accepts untrusted `(raw_rv32i_code + RUP_proof)` over raw UDP (`10.92.0.10:9292`), constructs the exact CNF covering **all $2^{128}$ 32-bit input tuples**, checks spatial memory bounds (`64 B` arena), termination, **ESP32-C3 rev v0.4 `sw + ID-trap` PMP-bypass immunity** ([`12-overnight-verdict`](../12-overnight-verdict/AUDIT.md)), and **full functional postconditions** (including **exact 4-word multiset permutation** via per-bit `popcount4` conservation, defeating Break 3's all-zeroing sort stub), verifies every RUP step in Ring-0 silicon, and issues an IEEE `CRC32` execution certificate.
   - Only M92p-RUP-certified RV32I machine code is streamed over USB-Serial-JTAG into **ESP32-C3** (`160 MHz`, RISC-V U-mode PMP + HW SHA-256) for native execution, while live 3-chip telemetry is rendered on **IdeaSpark ESP8266MOD** (`128x64` SSD1306 OLED).

---

## Directory Layout

- [`payloads/rv32i_rup_gate.h`](payloads/rv32i_rup_gate.h) — Freestanding C99 RV32I symbolic bit-blaster & 2-watched-literal RUP verifier shared verbatim between M92p Ring-0 silicon and the untrusted host CDCL prover (`0 libc`, `0 malloc`, structural CSE hash table, 16-way symbolic `lw`/`sw` MUX/DEMUX, ESP32-C3 `sw+trap` PMP guard, exact multiset `sort4` encoding).
- [`payloads/zero_os_cortical_rup.c`](payloads/zero_os_cortical_rup.c) — Zero-OS 64-bit x86-64 AVX bare-metal server (`10.92.0.10:9292`, AMT-safe Intel 82579LM DMA driver, 64-slot DDR3→L3 cortical bank + Ring-0 RUP proof gate + `RDTSC` & `RAPL` hardware energy metering; `.bss` is only `384 B`, all large arenas live above `64 MiB` physical DDR3).
- [`scripts/cdcl_rup_prover.c`](scripts/cdcl_rup_prover.c) — Zero-dependency C99 1-UIP CDCL SAT prover with MSB-first VSIDS priority, recursive conflict-clause minimization, Luby restarts, 128-bit counterexample extraction, and backward cone-of-influence RUP proof slicing.
- [`scripts/synthesize_and_prove.py`](scripts/synthesize_and_prove.py) — Pure-Python RV32I synthesizer for 3 behavioral contracts (`telemetry4_rup`, `sort4_multiset_rup`, `clamp_affine_rup`) and 4 adversarial red-team attacks (`atk_c3_pmp_sw_ecall`, `atk_oob_dynamic_store`, `atk_vacuous_zero_sort`, `atk_forged_rup_cert`).
- [`scripts/build_pxe.py`](scripts/build_pxe.py) — Cross-compiles `exp17_cortical_rup.pxe` (`53,632 B = 52.38 KiB < 64 KiB` real-mode PXE bound).
- [`scripts/run_3chip_organism.py`](scripts/run_3chip_organism.py) — End-to-end 3-chip orchestrator (16-packet sliding-window UDP uploader, `pyserial` or POSIX `termios`/`ioctl` UART fallback, `z3` or deterministic `PD6` checker, plus `--offline` self-test).

---

## 1. Offline Verification (No Hardware Required)

Requires only standard `python3`, `cc`, and `clang` (zero third-party Python packages):

```bash
python3 -B 17-cortical-rup-silicon/scripts/run_3chip_organism.py --offline
(cd 17-cortical-rup-silicon && shasum -a 256 -c SHA256SUMS)
```

---

## 2. Live 3-Chip Execution on the Mac mini Bench

1. Build `exp17_cortical_rup.pxe` (`53,632 B`) directly into the TFTP boot path and PXE-boot Lenovo M92p via Intel AMT:
   ```bash
   python3 17-cortical-rup-silicon/scripts/build_pxe.py ~/Projects/m92p-baremetal-lab/tftp/boot.pxe
   ```
2. Once M92p prints `EXP17_NODE_READY IP=10.92.0.10 UDP:9292`, run the 3-chip organism across M92p + ESP32-C3 + ESP8266 OLED:
   ```bash
   python3 17-cortical-rup-silicon/scripts/run_3chip_organism.py \
     --m92p-ip 10.92.0.10 \
     --bind-ip 10.92.0.1 \
     --c3-port /dev/cu.usbmodem1101 \
     --oled-port /dev/cu.usbserial-3120 \
     --prompt "Once upon a time, a little robot"
   ```
