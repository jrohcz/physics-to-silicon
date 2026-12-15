# Experiment 15: Zero-OS x86-64 AVX AI & Gigabit Ethernet Compute Node (Lenovo M92p)

[Česká verze (původní dokument)](README.cs.md)

The third physical silicon architecture in this repository (after `ESP8266EX` and `ESP32-C3`): a 14-year-old 64-bit x86-64 office desktop (**Lenovo ThinkCentre M92p Tiny**) booted over Ethernet (PXE) straight into 64-bit Long Mode with **zero operating system, zero Linux, zero Docker, zero TCP/IP stack, and interrupts disabled (`cli`)**.

This experiment applies the joint block-coding theorem from [`05-from-physics/geometry/radix/`](../05-from-physics/geometry/radix/README.md) (`5` trits packed per byte, $3^5 = 243 \le 256$) and pairs it with direct hardware energy metering in picojoules via Intel `RAPL` MSRs (`0x611` Package, `0x639` Core PP0), a custom bare-metal DMA driver for the **Intel 82579LM** Gigabit Ethernet controller (`PCI 00:19.0`), and in **15C** a real QAT-trained **BitNet b1.58** language model running 100% inside the `3 MiB` L3 cache at **`838.7 tok/s`** over Gigabit Ethernet.

---

## Hardware Bench & Methodology

- **Target machine:** Lenovo ThinkCentre M92p Tiny, **Intel Core i5-3470T** (Ivy Bridge, 1 core @ `2,900 MHz`, AVX1, no AVX2/FMA, `3 MiB` L3 cache), `4 GiB` DDR3 (`1333 MHz`), Intel 82579LM Gigabit Ethernet (`8086:1502`, `BAR0 = 0xF7C00000`).
- **Control host:** Direct 1GbE link (`10.92.0.1` <-> Intel AMT `10.92.0.2` / Zero-OS PXE node `10.92.0.10`).
- **Boot & telemetry:** 100% RAM-only PXE boot (local disk untouched); serial output captured via Intel AMT Serial-over-LAN (`PCI 00:16.3`).
- **Trampoline (`payloads/boot64_avx.s`, 1,024 B):** Switches from 16-bit Real Mode to 64-bit Long Mode, identity-maps `4 GiB` using 2 MiB huge pages (page tables at `0x40000..0x45FFF`, image ceiling `230,400 B`), enables SSE + AVX (`CR4.OSXSAVE`, `XCR0 = 0x07`), and jumps to `kmain` at `0x8000`.

---

## Experiment 15A: Zero-OS AVX AI, `atg-radix` 5t/B & RAPL Energy X-Ray (`zero_os_ai.c`)

- **Total bootable binary size:** `38,128 B` (`1,024 B` trampoline + `37,104 B` C payload)
- **Raw silicon transcript:** [`results/exp1_zero_os_ai.txt`](results/exp1_zero_os_ai.txt)

### 1. The Physical Memory Wall (`TEST A`, 256-bit AVX sequential read + RAPL)

| Level | Footprint | Throughput | PKG Power | Energy / Byte (PKG) | Energy / Byte (Core) |
|---|---:|---:|---:|---:|---:|
| L1D | 16 KiB | `91.42 GB/s` (98.5% of 32 B/cycle ceiling) | `9.79 W` | `107.07 pJ/B` | `82.90 pJ/B` |
| L2 | 128 KiB | `33.57 GB/s` | `10.02 W` | `298.70 pJ/B` | `235.72 pJ/B` |
| L3 | 1.5 MiB | `27.13 GB/s` | `10.45 W` | `385.21 pJ/B` | `306.85 pJ/B` |
| DDR3 | 64 MiB | `16.19 GB/s` | `12.33 W` | `761.74 pJ/B` (7.1x vs L1D) | `495.05 pJ/B` |

### 2. GEMV Showdown: `FP32` vs `Ternary 2b` vs `atg-radix` 5 trits/byte (`TEST B`, all kernels `err = 0`)

In `atg-radix`, 5 ternary weights `{-1, 0, +1}` pack into a single byte ($3^5 = 243 \le 256$, 99.1% byte utilization). For each 5-element input activation slice, the kernel precomputes a 243-entry lookup table (`972 B`, permanently resident in the 32 KiB L1D cache). The inner loop performs **zero multiplications and zero bit-unpacking shifts**, executing 5 ternary MACs per loaded weight byte via one table lookup and one add.

**`2048 x 2048` (4.19M weights, `L3 = 3,072 KiB`):**
- Pure Python baseline on modern Apple Silicon M4: `124,683 us` (`0.034 GMAC/s`)
- M92p `FP32` Scalar (`16,384 KiB`, DDR3): `4,660.87 us` | `0.89 GMAC/s` | `10,077.65 pJ/MAC`
- M92p `FP32` AVX-256 (`16,384 KiB`, DDR3): `1,097.95 us` | `3.82 GMAC/s` | `3,161.97 pJ/MAC` (`4 x 761.74 pJ = 3,047 pJ`, > 95% spent solely moving weights from DDR3)
- M92p Ternary 2b AVX (`1,024 KiB`, L3): `1,087.41 us` | `3.85 GMAC/s` | `2,320.42 pJ/MAC` *(fits in L3, yet stalls without AVX2 on elementwise bit-unpacking)*
- **M92p `atg-radix` 5 trits/byte (`824 KiB`, L3):** **`398.84 us`** | **`10.51 GMAC/s`** | **`913.98 pJ/MAC`** (`3.83 mJ/op`, `err = 0`) — **2.75x faster and 3.46x lower energy than AVX FP32** (and **313x faster** than pure Python on M4).

**`4096 x 2048` (8.38M weights):**
- `FP32` AVX-256 (`32,768 KiB`, DDR3): `2,231.16 us` | `3.75 GMAC/s` | `3,208.09 pJ/MAC`
- **`atg-radix` 5t/B (`1,648 KiB`, L3):** **`783.80 us`** | **`10.70 GMAC/s`** | **`913.95 pJ/MAC`** (**2.85x faster**, **3.51x less energy**, `err = 0`).

### 3. Peak Compute & 4-Layer 10.49M Transformer (`TEST C` & `TEST D`)

- **Peak `512 x 512` AVX GEMM (`TEST C`, 1 core):** `21.72 GFLOPS` (`7.49 FLOP/cycle @ 2,900 MHz`), `10.51 W`, `483.81 pJ/FLOP`.
- **4-layer Transformer (`d = 512, d_ff = 1536`, `10.49M` params) x 200 tokens (`TEST D`):**
  - `FP32` AVX-256 (`40,960 KiB`, DDR3): `357.15 tok/s` | `33.601 mJ/tok` (`12.00 W`) | `med = 2,807 us`, `max = 2,820 us`.
  - **`atg-radix` 5t/B (`2,072 KiB` — entire model fits in 3 MiB L3):** **`837.39 tok/s`** (`2.34x`) | **`11.470 mJ/tok`** (`2.93x` less, Core `8.936 mJ/tok`, `9.60 W`) | steady-state `med = 1,199 us`, `p99 = 1,201 us`, `max = 1,202 us` (**3 us = 0.25% tail spread** across 200 tokens; `min = 1,129 us` is the first token with empty KV cache).

---

## Experiment 15B: Zero-OS Gigabit Ethernet Compute Node (`zero_os_node.c`)

- **Total network server binary size:** `25,284 B` (`1,024 B` trampoline + `24,260 B` C payload: Intel 82579LM PCI DMA driver + ARP + UDP:9292 + `2048 x 2048` GEMV + `10.49M` Transformer + RAPL)
- **Raw silicon logs:** [`results/exp2_zero_os_node.txt`](results/exp2_zero_os_node.txt) and SOL boot log [`results/exp2_sol_boot.txt`](results/exp2_sol_boot.txt)

### Intel 82579LM Hardware Quirks Alongside Live Intel ME / AMT
1. **1-slot RX descriptor shift after PXE:** PXE UNDI ROM clears `RCTL.EN` after loading the image while leaving 1 prefetched descriptor inside the on-chip RX FIFO. Overwriting `RDBAL`/`RDH=0` without a MAC reset causes DMA to place packet `N` payload into `buf[N-1]` while writing status to `desc[N]`. Fix: clean **host-only MAC reset** (`CTRL.RST` bit 26 **without** `PHY_RST` bit 31, after acquiring `EXTCNF_CTRL.SWFLAG` and a PCI config read barrier per 82579 errata, skipping immediate MMIO flush, `25 ms` delay, then `DRV_LOAD` + `SLU`). Intel AMT on `10.92.0.2:16992/16994` stays 100% alive throughout.
2. **TX DMA stall on 82579LM:** Requires mirroring `TXDCTL(0) == TXDCTL(1) = 0x01410000` (`GRAN=1, COUNT_DESC=1, WTHRESH=1`, no prefetch), programming `TARC0 = 0x00200403` + `TARC1 |= 1` **before** `TCTL = 0x3103F0FA`, setting `KABGTXD |= 0x00050000`, and waiting for the PCIm2PCI arbiter (`0x05B54 & 0x01000000 == 0`) before ringing `TDT` due to shared Intel ME access.

### Live Measurements Over Gigabit Ethernet (`10.92.0.1` Client <-> `10.92.0.10:9292` Zero-OS M92p)
- **1. Raw Ethernet PING (200 RPCs):**
  - End-to-end RTT: `min = 124.0 us` | `med = 181.8 us` | `p99 = 242.5 us` | `max = 243.0 us`
  - Zero-OS M92p server handling: **`min = 0.4 us` | `med = 0.5 us` | `p99 = 0.5 us`** (> 93% of RTT and virtually all jitter come from the client OS UDP socket and Python).
- **2. `2048 x 2048` `atg-radix` GEMV over Ethernet (100 RPCs):**
  - End-to-end RTT: `min = 508.1 us` | `med = 542.0 us` | `p99 = 672.8 us` (M92p compute `med = 406.2 us`, wire + client OS `min = 98.2 us`)
  - Sustained wire throughput: **`1,820.0 RPC/s` (`7.63 GMAC/s` over Ethernet)** | RAPL **`4.03 mJ/RPC`** (Core `3.09 mJ/RPC`).
- **3. `10.49M` 4-layer `atg-radix` Transformer over Ethernet (100 autoregressive tokens, 1 RPC per token):**
  - End-to-end RTT: `min = 1,263.3 us` | `med = 1,391.2 us` | `p99 = 1,456.7 us` | `max = 1,456.7 us`
  - M92p bare-metal compute: `med = 1,194.3 us` (NIC DMA did not evict the 2,072 KiB weights from L3; offline 15A was `1,199 us`)
  - **End-to-end wire generation:** **`724.36 tok/s`** | RAPL **`10.99 mJ/tok`** (Core `8.46 mJ/tok`).

---

## Experiment 15C: Real Trained BitNet b1.58 LLM in 3 MiB L3 Cache (`zero_os_llm.c`)

Experiment 15C closes Red-Team Point 1: instead of synthetic weights from 15A/15B, bare-metal M92p runs a **real, from-scratch trained 7.88M BitNet b1.58 (`W1.58A32`) language model** whose entire compressed weights fit in **`2.16 MiB` (`2,267,088 B`)**, living completely inside the `3 MiB` L3 cache of the i5-3470T.

- **Total bare-metal LLM server binary:** **`38,552 B` (`37.6 KiB`)** (`1,024 B` trampoline + `37,528 B` C payload: Intel 82579LM driver + ARP + UDP:9292 + IEEE CRC32 + L3 layout repacking + full Transformer inference with RoPE, GQA, SubLN, ReLU², AVX1 `int8` tied `lm_head`, freestanding `fast_expf` with zero `libm`, RDTSC, and RAPL)
- **Source & artifacts:** [`payloads/zero_os_llm.c`](payloads/zero_os_llm.c), [`scripts/train_m92p_bitnet.py`](scripts/train_m92p_bitnet.py), [`scripts/m92p_llm_client.py`](scripts/m92p_llm_client.py), [`scripts/verify_offline_15c.py`](scripts/verify_offline_15c.py), [`model/m92p_bitnet_v1.bin`](model/m92p_bitnet_v1.bin) (`2.16 MiB`), [`model/tokenizer.json`](model/tokenizer.json), [`model/golden_eval.json`](model/golden_eval.json), [`model/train_meta.json`](model/train_meta.json)
- **Raw live silicon transcript:** [`results/exp3_zero_os_real_bitnet_llm.txt`](results/exp3_zero_os_real_bitnet_llm.txt)

### `M92P_BITNET_V1` Architecture & Training
- **Config:** `6` layers, `d_model = 384`, `d_ff = 1024` (`ReLU²`), GQA `6` Q heads / `2` KV heads (`head_dim = 64`), `SubLN` (`RMSNorm`, `eps = 1e-5`), `RoPE` (`theta = 10,000`), `max_seq_len = 256`, custom `2,048`-token ByteLevel BPE tokenizer, tied per-row `int8` QAT embedding / `lm_head`.
- **Parameters & footprint:** `7,877,760` total parameters (`7,077,888` ternary weights in `atg-radix` 5t/B + `786,432` tied `int8` embedding/`lm_head` + `13,440` `FP32` norm and scale parameters). Exported `model/m92p_bitnet_v1.bin` is **`2,267,088 B` (`2,213.95 KiB`, IEEE `CRC32 = 0x2a9820a4`)**.
- **Training (`scripts/train_m92p_bitnet.py`):** `12,000` steps (`393.2M` tokens of `roneneldan/TinyStories`, `bs = 128`, `seq = 256`) on a rented NVIDIA RTX 4090 in **`359.9 s`** (~6 minutes, `$0.35`) -> final **`val_loss = 1.5704` (`perplexity = 4.81`)**.

### Live Verification on Lenovo M92p Over Gigabit Ethernet (`10.92.0.1` <-> `10.92.0.10:9292`)
- **Raw UDP weight upload (`OP_LOAD_CHUNK=10` + `OP_LOAD_COMMIT=11`):**
  - `2,267,088 B` across `2,214` chunks in `502.5 ms` (`36.1 Mbps`) + IEEE `CRC32 = 0x2a9820a4` verification and repacking of all 36 ternary matrices into L3-optimal `[ng4, M, 4]` layout in **`22.38 ms`** -> **`525.2 ms` total** from cold node to live LLM server.
- **Bit-exact fidelity vs reference PyTorch/NumPy (`model/golden_eval.json`):**
  - **5 / 5 stories = `593 / 593` tokens 100% EXACT TOKEN-FOR-TOKEN MATCH** (freestanding bare-metal `fast_expf`, `rsqrt`, `RoPE`, and `atg-radix` LUT with zero `libm`).
- **Throughput & energy (UDP streaming `OP_LLM_BURST=15` over 1GbE):**
  - Average across 5 golden stories: **`838.7 tok/s` over the wire** (`CPU 845.0 - 853.3 tok/s`, **`1.17 - 1.18 ms/tok`**) | RAPL **`11.45 mJ/tok`** Package (Core **`8.71 - 8.77 mJ/tok`**, ~`9.6 W`).
  - Live custom prompt (`"Once upon a time, a little girl named Alice found a glowing blue star."`, encoded with zero external Python packages directly from `model/tokenizer.json`): `140` tokens in `171.0 ms` = **`818.5 tok/s` over the wire** (`826.7 tok/s` CPU) | RAPL **`11.74 mJ/tok`**.

Raw live sample generated on bare-metal i5-3470T with zero OS:
> *Once upon a time, a little girl named Alice found a glowing blue star. She was so excited and wanted to show it to her friends. She ran to her house and asked her mom if she could keep it.*
> *"Mom, can I keep it?" Alice asked.*
> *"Yes, you can keep it," her mom said.*
> *Alice was so happy that she put the glowing blue star on her head. She ran outside to show it to her friends.*

---

## Honest Boundaries & Open Red-Team Items

1. **Synthetic weights in 15A/15B (RESOLVED in 15C):** Random weights that fell into fixed point `[61, 61, ...]` were replaced in **15C** by a real trained BitNet b1.58 model (`val_loss = 1.5704`, `ppl = 4.81`) with UDP token streaming (`OP_LLM_BURST=15`) and `593/593` exact match against PyTorch/NumPy. This remains a small domain model (`7.88M` parameters trained on TinyStories, `256`-token context), not a general assistant.
2. **RAPL quantization on ping (`avg PKG = 0.0 uJ/RPC`) & spin-poll accounting:** Ivy Bridge RAPL resolution is `2^-16 J = 15.26 uJ` with ~1 ms update cadence, so a `0.5 us` window typically captures `0` ticks. Idle spin-poll power (`pause` at `2.9 GHz`, ~`8 - 9 W`) between client packets is also excluded from per-RPC windows. Next step: whole-batch RAPL delta + testing `MONITOR`/`MWAIT` on the RX descriptor cache line in ring-0 with `cli`.
3. **Separating `atg-radix` from Zero-OS & testing beyond L3:** A paired Linux baseline (`taskset -c 0`) on the identical i5-3470T (separating compression speedup from zero-OS tail jitter) and a matrix exceeding `3 MiB` L3 remain open.
4. **Rung 3 security:** `zero_os_node.c` and `zero_os_llm.c` are unencrypted UDP dataplane proofs on a direct cable. Full Rung 3 closure requires hardware `AES-NI` packet authentication and formal verification of the packet parser (matching `08` + `12`).

---

## Offline Verification & Reproduction

Verify the trained `M92P_BITNET_V1` model and freestanding C engine from `zero_os_llm.c` offline on any machine (no M92p hardware, no external Python packages — verifies `CRC32 = 0x2a9820a4` and all `593/593` golden tokens):

```bash
python3 scripts/verify_offline_15c.py
```

Build all three Zero-OS PXE images (no M92p required):

```bash
python3 scripts/build_x64_avx.py payloads/zero_os_ai.c /tmp/exp15a_ai.pxe
python3 scripts/build_x64_avx.py payloads/zero_os_node.c /tmp/exp15b_node.pxe
python3 scripts/build_x64_avx.py payloads/zero_os_llm.c /tmp/exp15c_llm.pxe
```

After PXE-booting `/tmp/exp15b_node.pxe` on M92p:

```bash
python3 scripts/m92p_client.py --keep-alive
```

After PXE-booting `/tmp/exp15c_llm.pxe` on M92p (uploads `model/m92p_bitnet_v1.bin` over UDP, checks CRC32 and 5/5 golden stories; standard-library Python only):

```bash
python3 scripts/m92p_llm_client.py --verify-golden
python3 scripts/m92p_llm_client.py --skip-load --prompt "Once upon a time, a little girl named Alice found a glowing blue star." --max-new 140
```

Optional from-scratch retraining on a CUDA GPU (`PyTorch` + `datasets` + `tokenizers`):

```bash
OUT_DIR=./m92p_out python3 scripts/train_m92p_bitnet.py
```
