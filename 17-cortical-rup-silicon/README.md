# Experiment 17: L3-Paged 504M Cortical Bank & Self-Verifying RUP Silicon (3-Chip Organism)

*([Česká verze: `README.cs.md`](README.cs.md))*

> **Three physical silicon architectures (`x86-64 AVX` + `RISC-V RV32I` + `Xtensa LX106`) operating as one zero-OS organism — with zero TCP/IP, zero Z3 inside the trusted computing base, and zero flash/eFuse writes.**

This experiment combines the findings from [`05-from-physics/geometry/radix/`](../05-from-physics/geometry/radix/README.md), [`06-polymorphic-device/`](../06-polymorphic-device/README.md), [`08-proof-carrying-silicon/`](../08-proof-carrying-silicon/README.md), [`12-overnight-verdict/`](../12-overnight-verdict/AUDIT.md), [`14-state-geometry/`](../14-state-geometry/README.md), and [`15-zero-os-x86-datacenter/`](../15-zero-os-x86-datacenter/README.md) into a single live 3-chip pipeline on the Mac mini bench:

1. **Part 1 — L3-Paged 64-Column Cortical Bank on Zero-OS Bare Metal (`Lenovo M92p`, `i5-3470T`, `504.3M` params):**
   - Instead of streaming a monolithic model across the DDR3 memory wall (`761.74 pJ/B` in Experiment 15A) on every token, physical DDR3 (`141.05 MiB` out of `4 GiB` RAM, `47x` larger than L3) holds a bank of **64 specialist `atg-radix` (`5 trits/byte`, $3^5 = 243 \le 256$) BitNet b1.58 cortical columns** (`64 × 2,311,040 B = 64 × 7.88M = 504.3M` ternary + int8 parameters).
   - An active `2.204 MiB` specialist column is paged from cold DDR3 into the **`3 MiB` L3 working slot** via unrolled 256-bit AVX `vmovaps` loads/stores (`OP_CORTICAL_PAGE_IN = 20`, measured median `319.9 us` (`7.22 GB/s`), `3.475 mJ` RAPL) and then streams tokens **100% inside L3** (`OP_L3_BENCH = 21` / `OP_LLM_BURST = 15`), directly benchmarked on silicon against per-token cold-DDR3 thrashing across the 64-slot vault (`OP_THRASH_BENCH = 22`).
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
   python3 17-cortical-rup-silicon/scripts/build_pxe.py ~/Projects/m92p-baremetal-lab/tftpboot/boot.pxe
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

---

## 3. Verified Live 3-Chip Silicon Results (`results/exp17_live_3chip_run.txt`)

Captured live on December 15, 2026 across all three physical chips (`Lenovo M92p i5-3470T` + `ESP32-C3` + `ESP8266EX SSD1306 OLED`), zero OS, zero TCP/IP, zero Z3 in TCB, zero flash writes (SOL boot log in [`results/exp17_sol_boot.txt`](results/exp17_sol_boot.txt), full transcript in [`results/exp17_live_3chip_run.txt`](results/exp17_live_3chip_run.txt)):

| Stage / Silicon Metric | Measured Live Result | Notes |
| --- | --- | --- |
| **Zero-OS PXE image (`exp17_cortical_rup.pxe`)** | `53,632 B` (`52.38 KiB`) | Booted in 37 TFTP blocks; `0 OS, 0 TCP, 0 Z3, 0 interrupts` |
| **Model upload (16-pkt sliding-window UDP)** | `27.4 ms` (`662.5 Mbps`) | `2,267,088 B` (`CRC32 = 0x2a9820a4`); 64-slot DDR3 populate `46.5 ms` |
| **AVX-256 DDR3 -> L3 cortical swap (`2.204 MiB`)** | `319.9 us` med (`7.22 GB/s`) | `min 299.0 us`, `p99 383.0 us`; RAPL `3.475 mJ/swap` (Core `2.264 mJ`) |
| **Hot 3 MiB L3 cortex (64-tok bare-metal)** | `910.1 tok/s` (`1.099 ms/tok`) | RAPL `10.75 mJ/tok` (Core `8.24 mJ/tok`) |
| **Cold 141 MiB DDR3 thrash (64 distinct slots)** | `875.6 tok/s` (`1.142 ms/tok`) | RAPL `11.30 mJ/tok` (Core `8.45 mJ/tok`) |
| **Golden #1 bit-exact UDP stream (`120/120`)** | `854.1 wire tok/s` (`862.9 CPU`) | `120/120` exact match vs PyTorch, `11.21 mJ/tok` |
| **M92p Ring-0 RUP ACCEPT (`telemetry4_rup`)** | `128.75 ms` (`1,137.05 mJ`) | `11,759` RUP steps (`454,400 B`, `tx 6.5 ms`), `CERT = 0xbf6832c4` |
| **M92p Ring-0 RUP ACCEPT (`sort4_multiset_rup`)** | `142.66 ms` (`1,267.82 mJ`) | `19,651` RUP steps (`660,564 B`, `tx 7.9 ms`), all $2^{128}$ inputs, `CERT = 0x4efbe1a4` |
| **M92p Ring-0 RUP ACCEPT (`clamp_affine_rup`)** | `0.38 ms` | `38` RUP steps (`2,496 B`, `tx 0.3 ms`), `CERT = 0x0938fa51` |
| **M92p Ring-0 Red-Team Rejections (`4/4`)** | `0.7 us` to `408.4 us` | `atk_c3_pmp_sw_ecall` blocked in `0.7 us` (`status=4`), all `CERT = 0x00000000` |
| **ESP32-C3 U-mode execution (`160 MHz` RISC-V)** | `9/9` vectors exact (`0.40-0.49 us`) | `64-78` cycles, `pmpcfg0 = 0x0c080b08`, HW SHA-256 HMAC, `canary_ok = 1` |
| **ESP8266EX `128x64` SSD1306 OLED verdict** | `1,066 B` PD6 displayed (`5,000 ms`) | Live measured telemetry rendered on physical OLED (`sha256=a4cbea395d67e413`) |

### Key Empirical Surprise: `atg-radix` Already Breaks the Ivy Bridge DDR3 Wall

Before running on silicon, we expected per-token thrashing across `141.05 MiB` of cold DDR3 (`47x` larger than L3) to collapse throughput sharply, making explicit DDR3->L3 copying pay off in under 1 token. Real hardware proved something even more interesting:

- Reading a fresh `2.204 MiB` specialist slot from cold DDR3 on every token still sustained **`875.6 tok/s`** (`11.30 mJ/tok`), only **`3.8%` slower** and **`5.1%` higher energy** than hot 3 MiB L3 (`910.1 tok/s`, `10.75 mJ/tok`).
- **Why:** packing 5 ternary weights per byte (`atg-radix`) reduces weight traffic by `20x` vs FP32 (`2.204 MiB/tok` -> `~1.9 GB/s` sequential demand, well below Ivy Bridge dual-channel DDR3 streaming bandwidth of `7.22+ GB/s`). The hardware L2/L3 stream prefetcher hides almost all DDR3 latency behind the L1D LUT compute.
- **Architectural consequence:** an explicit `memcpy` page-in (`319.9 us`, `3.475 mJ`) only breaks even when staying in the same specialist column for **at least `7.4` consecutive tokens** (latency) or **`6.3` tokens** (RAPL energy). For per-token sparse MoE routing across 64 specialists (`504.3M` params), streaming packed `atg-radix` columns straight from DDR3 already runs at `875+ tok/s` with zero copy overhead.
