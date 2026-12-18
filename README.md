# physics-to-silicon

> **Deriving minimal, formally verified computing machines from behavioral contracts and physical limits — tested on bare-metal Xtensa, RISC-V, and x86-64 silicon.**

Most of the modern computing stack above physics optimizes for human working memory and runtime generality. This repository asks a constructive question:

1. **Downward to physics:** If we specify *only* what external observers can demand and what physical transitions or noise budgets cost, which architectural structures (registers, time pointers, circular/quadrature phase coordinates, block radices, Fermi-like threshold capacities) emerge out of mathematical necessity — and which conventional abstractions disappear?
2. **Upward to bare silicon:** When universality moves from **runtime** to **synthesis time** — compiling intent directly into verified bare-metal machines with zero OS, zero VM, and zero human-readable middle — what survives hostile red-team attacks and hardware joule measurements across real chips?

The repository preserves every positive result, mathematical certificate, hardware silicon discovery, and **failed/pruned hypothesis**. Start with the offline checkers below (which require no attached boards), the [overnight silicon audit](audit/2026-12-15/README.md), and the [campaign report](OVERNIGHT-2026-12-15.md).

*(Originally started on December 14, 2026 under the working title `lets-break-computer-science`.)*

---

## Headline Results Across Physics, Proofs & Three Silicon Architectures

1. **Zero-OS 64-bit x86-64 Gigabit Ethernet & Real BitNet b1.58 LLM in L3 Cache (`15`):**
   - Applying the joint radix block rule from [`05-from-physics/geometry/radix/`](05-from-physics/geometry/radix/README.md) (`5` trits per byte, $3^5 = 243 \le 256$, zero multiplications and zero bit-unpacking shifts), a **38,552-byte (`37.6 KiB`)** bare-metal x86-64 server ([`zero_os_llm.c`](15-zero-os-x86-datacenter/payloads/zero_os_llm.c): Long Mode + AVX1 trampoline, custom AMT-safe PCI DMA driver for Intel 82579LM, ARP/UDP, freestanding math with zero `libc`/`libm`, zero TCP/IP, zero interrupts `cli`, hardware RAPL metering) runs a real QAT-trained **7.88M BitNet b1.58 LLM** (`2.16 MiB` total weights, 100% resident inside the **3 MiB L3 cache** of a 2012 Intel Core i5-3470T) at **`838.7 tok/s` streamed over Gigabit Ethernet** (`11.45 mJ/tok` RAPL, **`593/593` exact token-for-token match** against PyTorch).
   - Bare-metal Ethernet RPC latency on the node is **`0.4 - 0.5 us`** (`p99 = 0.5 us`), while hardware RAPL isolates the DDR3 memory wall (`761.74 pJ/B` vs `107.07 pJ/B` in L1D, accounting for **> 95%** of FP32 AVX GEMV energy) and shows why elementwise 2-bit ternary unpacking stalls (`3.85 GMAC/s`) where joint 5-trit block lookup breaks through (`10.70 GMAC/s`, `3.51x` lower `pJ/MAC`).
2. **Cross-Architecture Portable Continuation & Time-in-Registers Prefill (`18`):**
   - Carrying the behavioral observability principle from `13`/`14` into the live bare-metal BitNet b1.58 LLM, an Apple Silicon Mac (`arm64`) generates `109` tokens, exits, and leaves only a **`192-byte`** continuation file (`4,096x` smaller than the `786,432 B` live KV cache). The 2012 zero-OS `x86-64` Lenovo M92p resumes from those 192 bytes (`+43` tokens, `252 B`), and a separate Mac process finishes the remaining `23` tokens (`283 B`) with **`175/175` verbatim token match** (including mid-sentence handoff), alongside `5/5` golden handoffs (`395` tokens, `144/144` KV CRC32 pairs).
   - Packing `4` known time positions into each AVX `atg-radix` lookup vector ([`lanes.inc`](18-time-in-registers/lanes.inc) — fitting inside the `32 KiB` L1D cache where width-4 beats width-8) and pruning the unobservable layer-6 tail (`15.28%` fewer ternary weights) cuts on-chip prefill time **`2.55x - 2.82x`** (`128.46 -> 46.86 ms` at 128 IDs), reduces CPU package energy by **`~64%`** (`1,234.5 -> 442.3 mJ` RAPL), and drops end-to-end wire wait to first new token **`3.44x`** (`169.44 -> 49.29 ms`). Verified across **`712,458,240` KV bytes with `0` byte differences** (1-bit negative control: `197,996` differing bytes).
3. **Proof-Carrying Native Silicon & Live ESP32-C3 Hardware RISC-V PMP Bypass (`06`, `08`, `12`):**
   - On **ESP8266EX** ([`06-polymorphic-device/`](06-polymorphic-device/README.md)), a **2,640-byte** zero-OS receiver switches live between Z3-proved 32 B and 192 B OLED/LED machines with zero reflash (versus a 119.4 MB Linux/Docker/Python/SQLite/HTTP baseline).
   - On **ESP32-C3** ([`08-proof-carrying-silicon/`](08-proof-carrying-silicon/README.md)), a **2,192-byte** bare-metal RV32I M-mode monitor executes Z3-verified, HW-SHA256-signed native RV32I machine code directly at **160 MHz** (`0.83 us - 6.31 us`, zero VM, zero reflash).
   - Hostile testing ([`12-overnight-verdict/AUDIT.md`](12-overnight-verdict/AUDIT.md)) broke all three unhardened layers live, uncovering an undocumented **ESP32-C3 rev v0.4 hardware RISC-V PMP bypass**: with `PMP.L = 0`, a U-mode `sw` to PMP-denied M-mode SRAM immediately followed (0 NOPs) by an ID-stage trap (`ecall`, `ebreak`, illegal opcode) **commits an arbitrary 32-bit write into M-mode SRAM** (`mcause=7`, `mstatus.MPP=0x1800`). Follow-up RAM-only testing ([`PMP-LOCK-VERIFICATION.md`](12-overnight-verdict/PMP-LOCK-VERIFICATION.md)) confirmed `PMP.L = 1` (`W = 0`) blocks the write for immutable M-mode regions while leaving writable M-mode SRAM dependent on bus-level PMS / World Controller + pre-execution Z3 binary verification (which rejected every exploit payload in `< 0.5 ms`). *(Single-bench hardware observation; independent multi-board confirmation and root-cause scope remain open.)*
4. **Hardware TRNG GF(2) Subspace Collapse Caught Live on Silicon (`10`):**
   - Entropy-starved ESP32-C3 hardware TRNG (`0x600260B0`, `DIG_CLK8M_EN=0`, SAR OFF, 14-cycle bursts) passes standard 1st-order randomness tests (`H_bit = 1.000000`, `H_byte = 7.9974`, `chi2 p = 0.84-0.92`, `16,384/16,384` unique words) while trapped 100% inside a **29-dimensional GF(2) linear subspace** (`rank = 29/32`, 3 exact parity invariants across all 16,384 words). Enabling one physical entropy source immediately restores `32/32` rank.
5. **Architectural Structures Derived Purely from Behavior, Topology & Thermal Physics (`05`, `13`, `14`, `16`):**
   - **Emergence of a time register (`13`):** An 8-slot recurring agenda needs 8 bits unrestricted, but constraining every event to at most **1 bit flip** forces **11 bits** (`46` distance-2 futures `> C(10,2) = 45`), causing a 3-bit cyclic Gray time pointer to emerge from mutation locality alone (while removing the pointer in 8 bits explodes synthesized FPGA logic ~60x from `31` to `1,813` LUT4s).
   - **Beyond binary cells — lines vs. circles & potential-well shaping (`14`):** No 8 bounded linear axes of *any* finite resolution (`P_q^8`) can run the 8-slot agenda under 1-step moves (9 suffice; ternary `P_3` requires **10 axes**, proved via replayable RUP UNSAT certificates). Five movable elements uniquely force **1 eight-phase circle + 4 four-phase paired circles**. Under isotropic readout and thermal noise (`0.995 <= eta <= 1.007`), **every** regular linear-axis system fails single-shot `< 10^-9` readout while circular `C4` succeeds because tangential thermal jitter projects onto Cartesian sensors at second order (`1 - cos theta`); adding a `1/120` third spatial harmonic reshapes the barrier slope so 5 circles pass under identical stiffness limits.
   - **Spectral hiding & direct Fermi-capacity actuation (`05/resonance`, `16`):** An exact population count over 32,768 sites can live in a coupled resonator spectrum while remaining hidden (`<= 7.60e-8`) from every exterior boundary contact (including passive back-acting loads). Replacing force summation (`30.5 ppm` bias fragility) with a **fixed-capacity receiver** containing a single movable energy level lifts bias tolerance 2,700x to `+-1/12` with non-equilibrium failure `<= 2.83e-10`.
6. **What Must Survive — `29 B` Continuation, `147.9 MB` Weight-Bank Elimination, Live `2 B` Cross-Arch Handoff & The Right to Revise (`19`, `20–27`):**
   - **Exact behavioral minimums & `192 B -> 29 B` reconstruction (`19`):** Two pasts (`Let` vs. ` Let`) emit `254` identical greedy tokens (`0` bits without intervention), yet split (` Tom` vs. ` Lily`) if a human inserts ` to` at step **`241`** — proving an exact `1`-bit survival bound through step 241. Over `2,044` single-token histories (`49,056` matched IDs across `arm64` and zero-OS `x86-64`), behavioral quotients yield exact `9 / 10 / 11`-bit bounds and standalone model-free binary tables (`2,735 - 47,699 B`, `34,748/34,748` checks). Enumerative coding of deviations compresses Experiment 18's `192 B` story to **`29 B`** (`149,876,736` exact KV bytes verified) at a measured ~3x RAPL energy/time trade-off (`151.82 ms` / `1,471 mJ` vs. `48.72 ms` / `454 mJ`).
   - **From `147.9 MB` of weights to `2 B` on bare metal and the right to change your mind (`20–27`):** On the fixed ` and farmer` behavioral slice of the Experiment 17 BitNet model, the entire **`147,906,560 B`** 64-variant weight bank disappears (`20`); bare-metal Lenovo images verify `131,073` paths across `2,164,256` responses (`21`) and execute a **live 2-byte `Mac -> zero-OS Lenovo -> Mac` handoff** with zero neural-network weights (`26`, interactive [`Dva-bajty.html`](20-27-how-much-past-must-survive/26-jeden-okamzik/Dva-bajty.html)). Allowing future human revisions (`27`) jumps the exact message minimum from **`1 bit`** (read only) to **`14 bits`** (1 revision, `10,832` classes) to **`18 bits`** (2 revisions, `134,948` classes; unlimited revisions force all `262,144` states and a rigid 1:1 physical switch wiring under single-flip transitions).
7. **[First contact · From stone to rain in two bits](28-32-first-contact/README.md) (Experiments 28 and 32)**
   - A program on the bare-metal Lenovo learned to move a simulated stone using feedback from a second core. A misread training question changed its future answers. A fixed shoreline driven by rain reproduced **96/96** recorded test answers, including the same four mistakes. For this dialogue, the two possible next answers are a minimal fixed-width description of the past. Both players share the rules in advance. [Try the offline demo](28-32-first-contact/two-bits.html) or [inspect the 97 handoffs](28-32-first-contact/lab/results/rain/echo/transfer/assessment.json).

---

## Repository Map

### I. Physical Foundations, x86 Boot Sectors, FPGA RTL & Information Bounds
- **[`00-physics-map/`](00-physics-map/README.md)** — Physical computation substrates (`01`), audit of 12 sacred CS/hardware assumptions with falsifiable kill-tests (`02`), and adversarial cross-critiques (`03a`, `03b`).
- **[`01-delete-the-middle/boot-sector-calendar/`](01-delete-the-middle/boot-sector-calendar/README.md)** — 512-byte zero-OS x86 boot-sector calendar on SeaBIOS (hardware RTC alarm + VGA text + `HLT` at `0.0 mIPS` idle).
- **[`05-from-physics/`](05-from-physics/README.md)** — Proofs, chip reanalyses, and bare-metal/RTL prototypes:
  - [`live-calendar/`](05-from-physics/live-calendar/README.md) & [`durable-calendar/`](05-from-physics/durable-calendar/README.md) — 512 B dual-IRQ editable x86 calendar (zero software register spills) and 1,536 B crash-safe calendar surviving 25 forced crashes across 13 persistent bytes with live schema upgrade.
  - [`fpga/`](05-from-physics/fpga/README.md) — Z3-proved CPU-free Verilog observer (`iCE40 HX8K`, 8x fewer enabled RAM read ports).
  - [`geometry/`](05-from-physics/geometry/README.md) & [`geometry/radix/`](05-from-physics/geometry/radix/README.md) — Arithmetic tensor geometry, triangle communication lower bounds (`1.516899n`), block capacity theorem ($\sum \lfloor \log_2 D_j \rfloor \ge n$), and GF(3) ternary circuits over archived RRAM supports.
  - [`resonance/`](05-from-physics/resonance/README.md) — Spectral wave observer on 32,768 coupled sites, exterior undetectability bound, distributed 48x57 filter, and spectral width rigidity theorem ([interactive Czech demo](05-from-physics/resonance/pokus.html)).
  - [`rram/`](05-from-physics/rram/README.md), [`noise/`](05-from-physics/noise/README.md), [`one-bit/`](05-from-physics/one-bit/README.md), [`path/`](05-from-physics/path/README.md), [`free-window/`](05-from-physics/free-window/README.md), [`machine/`](05-from-physics/machine/README.md), [`scale/`](05-from-physics/scale/README.md), [`energy/`](05-from-physics/energy/README.md), and standalone lab [`laborator.html`](05-from-physics/laborator.html).

### II. Dual-Board Microcontroller Silicon Bench (`ESP8266EX` + `ESP32-C3`)
- **[`06-polymorphic-device/`](06-polymorphic-device/README.md)** — 2,640 B zero-OS polymorphic receiver on physical IdeaSpark ESP8266MOD + Z3 verifier + pixel-exact [`oled.html`](06-polymorphic-device/oled.html) + Docker/Linux instruction accounting ([`COMPARISON.md`](06-polymorphic-device/COMPARISON.md)).
- **[`08-proof-carrying-silicon/`](08-proof-carrying-silicon/README.md)** — 2,192 B native RV32I M-mode monitor @ 160 MHz on physical ESP32-C3 (Z3 binary verification + HW SHA-256 + HW RISC-V PMP).
- **[`09-alien-synthesis/`](09-alien-synthesis/README.md)** — *(Honest Negative / Pruned)* Bounded Z3 superoptimization vs. Clang 19.1.7 `-O3` (all 3 apparent wins tied on 1-line C rewrites; Clang won with branching on `clip`) + unverified 111.67 ACKed fps OLED I2C overclock.
- **[`10-beyond-binary-silicon/`](10-beyond-binary-silicon/README.md)** — Live ESP32-C3 TRNG `29/32` GF(2) subspace collapse (`10A`), dual-crystal `-9 ppm` drift & `50 ns` timer agreement (`10C`), plus pruned Ising noise solver (`10B`) and pulse-timing link (`10D`) negatives.
- **[`12-overnight-verdict/`](12-overnight-verdict/AUDIT.md)** & **[`audit/2026-12-15/`](audit/2026-12-15/README.md)** — Hostile 3-layer red-team audit, live ESP32-C3 `sw + ID-trap` PMP bypass PoC ([`redteam_08_poc.py`](12-overnight-verdict/redteam_08_poc.py)), RAM-only `PMP.L = 1` verification ([`verify_pmp_lock.py`](12-overnight-verdict/verify_pmp_lock.py)), and paired repeat-run audit.

### III. State-Space Geometry, Topology & Direct Physical Actuation (in Czech)
- **[`13-calendar-from-behavior/`](13-calendar-from-behavior/README.md)** ([česky `CTI.md`](13-calendar-from-behavior/CTI.md)) — Exact 8-bit vs. 11-bit behavioral state bounds, 110,592 mapped gate-level checks across 6 synthesized `iCE40` machines, and standalone [`kalendar.html`](13-calendar-from-behavior/kalendar.html).
- **[`14-state-geometry/`](14-state-geometry/README.md)** — 15 proofs and physical models beyond binary cells (9-line & 10-ternary-line bounds with C++17-verified RUP certificates, 5-circle clock theorem, non-planar single-particle genus `g >= 179`, Kramers/first-passage & 3rd-harmonic potential shaping, 142x3 routed netlists, 8 offline HTML labs, and 17-page illustrated vector report [`experiment-14.pdf`](14-state-geometry/experiment-14.pdf)).
- **[`16-prime-pusobeni/`](16-prime-pusobeni/README.md)** — Direct physical actuation without sensors or rounding: passive boundary invisibility, force-cancellation fragility vs. potential barriers ([`JAMKA.md`](16-prime-pusobeni/JAMKA.md)), and fixed-capacity single-level threshold actuation ([`KAPACITA.md`](16-prime-pusobeni/KAPACITA.md), [`tah.html`](16-prime-pusobeni/tah.html)).

### IV. Zero-OS x86-64 AVX AI, L3 Cortical Paging, On-Chip RUP Gate & Cross-Architecture Continuation (`Lenovo M92p` + Dual MCU + Apple Silicon)
- **[`15-zero-os-x86-datacenter/`](15-zero-os-x86-datacenter/README.md)** ([česky `README.cs.md`](15-zero-os-x86-datacenter/README.cs.md)) — Bare-metal Long Mode + AVX1 + hardware RAPL energy X-ray (`15A`), 24.7 KiB AMT-safe Intel 82579LM Gigabit Ethernet compute node with `0.5 us` server handling (`15B`), and 37.6 KiB bare-metal **7.88M BitNet b1.58 LLM server** (`2.16 MiB` in `atg-radix` 5t/B inside `3 MiB` L3 cache) streaming exact stories at **`838.7 tok/s` over 1GbE** (`11.45 mJ/tok`, `593/593` token match, `15C`).
- **[`17-cortical-rup-silicon/`](17-cortical-rup-silicon/README.md)** ([česky `README.cs.md`](17-cortical-rup-silicon/README.cs.md)) — **52.4 KiB Zero-OS 3-Chip Organism** combining (1) a **64-column (`504.3M`-parameter, `141 MiB` DDR3) L3-paged `atg-radix` BitNet cortical bank** paged into the `3 MiB` L3 cache via AVX-256 (`2.204 MiB` active column, `593/593` golden tokens preserved across multi-slot swaps) and benchmarked against cold-DDR3 thrashing, with (2) an **on-chip Ring-0 RV32I symbolic bit-blaster + 2-watched-literal RUP UNSAT proof verifier** (`zero Z3` in TCB, proving full $2^{128}$ 32-bit safety, ESP32-C3 `sw+trap` PMP-bypass immunity, and exact multiset sorting) gating live execution on **ESP32-C3** (`160 MHz` U-mode PMP) and live telemetry on **ESP8266EX** (`128x64` SSD1306 OLED).
- **[`18-time-in-registers/`](18-time-in-registers/README.md)** ([česky `README.cs.md`](18-time-in-registers/README.cs.md)) — Cross-architecture `192 B` continuation (`arm64` <-> zero-OS `x86-64`, `175/175` tokens verbatim, `4,096x` smaller than live KV cache) and time-in-registers AVX prefill (`2.74x` on-chip speedup, `-64%` RAPL package energy, `169.44 -> 49.29 ms` wire wait at 128 IDs, `712,458,240` exact KV bytes verified).
- **[`19-what-must-survive/`](19-what-must-survive/README.md)** ([česky `README.cs.md`](19-what-must-survive/README.cs.md)) — Exact behavioral lower bounds (`0` vs. `1` bit at step 241; `9/10/11`-bit quotients over `2,044` histories compiled into weight-free machines), **`29 B`** enumerative story continuation (`149.88M` KV bytes verified, measured ~3x RAPL latency/energy trade-off), plus non-canonical tokenization and sampler-state limits (`+8` bits).
- **[`20-27-how-much-past-must-survive/`](20-27-how-much-past-must-survive/README.md)** ([česky `VYSLEDKY-20-27.md`](20-27-how-much-past-must-survive/VYSLEDKY-20-27.md)) — Eight-experiment suite (`20–27`) eliminating the `147.9 MB` 64-variant weight bank, proving `63`/`64`-bit single-move and synchronization thresholds (`22–23`), streaming order & concurrency bounds (`24–26`, live **2-byte Mac ↔ zero-OS Lenovo ↔ Mac** handoff + standalone [`Dva-bajty.html`](20-27-how-much-past-must-survive/26-jeden-okamzik/Dva-bajty.html)), and the **`1 / 14 / 18`-bit right-to-revise** theorem forcing 1:1 physical switch wiring (`27`).
- **[`28-32-first-contact/`](28-32-first-contact/README.md)** ([česky](28-32-first-contact/lab/README.md)) — Experiments 28 and 32. Two physical CPU cores, simulated wave memory, an exact two-bit handoff and [three offline downloads](28-32-first-contact/README.md#downloads).

---

## Offline Verification (No Hardware Required)

Every major mathematical proof, archived measurement table, RUP certificate, and bare-metal LLM checkpoint can be audited offline using standard Python 3 and a C/C++ compiler:

```bash
# 1. Overnight dual-MCU silicon campaign & repeat-run arithmetic audit
python3 audit/2026-12-15/verify.py

# 2. Arithmetic tensor geometry, ternary intersection circuits & spectral observer bounds
(cd 05-from-physics/geometry/radix && sh check.sh)
(cd 05-from-physics/resonance && python3 -B certificate.py)

# 3. Behavioral 11-bit proof & all 110,592 mapped gate-level state checks (Experiment 13)
(cd 13-calendar-from-behavior && shasum -a 256 -c SHA256SUMS && python3 -B proof.py && bash run.sh)

# 4. State-space geometry rational/interval bounds & C++17 RUP UNSAT certificates (Experiment 14)
(cd 14-state-geometry && shasum -a 256 -c SHA256SUMS && python3 -B short_axes.py && python3 -B ternary.py)

# 5. Zero-OS BitNet b1.58 LLM CRC32 & 593/593 exact token replay in freestanding C (Experiment 15C)
(cd 15-zero-os-x86-datacenter && shasum -a 256 -c SHA256SUMS && python3 -B scripts/verify_offline_15c.py)

# 6. Direct physical actuation rational bounds & 81,536 occupancy checks (Experiment 16)
(cd 16-prime-pusobeni && python3 -B meze.py && python3 -B kapacita.py)

# 7. 52.4 KiB Zero-OS L3-paged 504M cortical bank + C99 RV32I RUP proof gate & red-team suite (Experiment 17)
(cd 17-cortical-rup-silicon && shasum -a 256 -c SHA256SUMS && python3 -B scripts/run_3chip_organism.py --offline)

# 8. Cross-architecture portable continuation & time-in-registers prefill audit (Experiment 18)
(cd 18-time-in-registers && shasum -a 256 -c MANIFEST.sha256 && python3 -B verify.py && python3 -B build.py --host-only && python3 -B verify.py --host)

# 9. Exact behavioral minimums, weight-free tables & 29 B reconstruction audit (Experiment 19)
(cd 19-what-must-survive && shasum -a 256 -c MANIFEST.sha256 && python3 -B verify.py)

# 10. Eight-experiment suite: weight-bank elimination, 2 B handoff & right-to-revise (Experiments 20-27)
(cd 20-27-how-much-past-must-survive && python3 -B overit.py)

# 11. First contact (Experiments 28 and 32)
(cd 28-32-first-contact/lab && python3 -B bezcasu.py prenos '@10 11111111')
(cd 28-32-first-contact/lab && python3 -B overit.py)
```

---

## What Survived Every Attack (The Irreducible Skeleton)

Deleting human-facing layers does not repeal physics or adversarial security:

- **Data movement & representation geometry dominate arithmetic:** Hauling 4-byte weights from DDR3 burned > 95% of GEMV package energy (`3,047 / 3,162 pJ`); non-binary symbols only beat binary hardware when processed as joint blocks ($3^5 \le 2^8$), while circular/quadrature state trajectories physically outlast linear levels under isotropic noise.
- **Optimizing compilers still rule clean ISA kernels:** Bounded SMT synthesis did not beat Clang `-O3` once C idioms were clean or branching helped (`09`).
- **No single isolation or statistical check is self-sufficient:** Unlocked silicon `PMP.L = 0` leaked `sw + ID-trap` writes into M-mode SRAM (`12`), 1st-order entropy/chi-square tests missed a 29/32 GF(2) TRNG collapse (`10A`), and formal specs passed zeroing stubs until tested adversarially with negative controls.
- **Portable history, permitted revisions & physical transitions (`13`, `14`, `18`, `19`, `20–27`):** A running process and its `786 KiB` live KV cache (or even a `147.9 MB` weight bank on a bounded contract) do not need to migrate across architectures — what must survive is strictly governed by *which future interventions and revisions remain permitted* (`192 B -> 29 B -> 2 B`, `1 / 14 / 18` bits), *what moves matter allows* (`6` vs. `63` vs. `64` positions), and the measured latency/energy budget of reconstructing state on silicon.
- **Formal verification becomes mandatory once humans leave the middle** — and the specifications, hardware barriers, and thermodynamic budgets must be cross-checked together.

## License

[MIT](LICENSE) · All physical hardware tests use reversible flash or RAM-only boot (`zero eFuses touched`).
