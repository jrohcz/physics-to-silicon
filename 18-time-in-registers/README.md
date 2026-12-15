# Experiment 18: Time in Registers

[Česká verze (původní dokument)](README.cs.md)

**A Mac mini started a story. The original process exited. A 2012 zero-OS Lenovo continued from 192 bytes, and a separate process on the Mac finished the story.** All 175 generated tokens — including end-of-sequence — match an uninterrupted run verbatim. Both machines already held the same model weights.

December 15, 2026 · Apple Silicon Mac mini (`arm64`) and Lenovo ThinkCentre M92p Tiny (Ivy Bridge, `x86-64`, single core, AVX1, zero OS), connected directly over Ethernet. Built on [Experiment 15C](../15-zero-os-x86-datacenter/README.md) (upstream commit [`f2ea39fe`](https://github.com/jrohcz/lets-break-computer-science/tree/f2ea39fe7bd89f082b699689bcc4e44f4792bf36/15-zero-os-x86-datacenter)) with zero changes to model weights or vocabulary. All source code, bootable PXE images, raw measurements, and offline verifiers are included.

## Where the Machines Handed Over the Sentence

| Last excerpt produced in step | Computed by | New IDs | File after step |
|---|---|---:|---:|
| *… She said, "I'm playing with my toys!"* | Mac, process 1 | 109 | [192 B](results/story/1-mac.e18) |
| *… The little girl was so happy. She ran around the room,* | Lenovo (zero-OS x86-64) | 43 | [252 B](results/story/2-lenovo.e18) |
| * playing with her toys and having lots of fun. She was so happy that she had found something so special.* | Mac, new process | 23 | [283 B](results/story/3-mac.e18) |

Even mid-sentence, the text is never re-tokenized. The prompt had 20 IDs including BOS. Out of the first 129 visible IDs, the model had already processed 128; the last emitted ID waits as the next input step.

- **On disk:** `128 x 11` bits take exactly `176 B`. A 12-byte header stores the magic/version, weight CRC32, processed ID count, and pending last ID, followed by the packed history and a 4-byte file CRC32 — **`192 B` total**.
- **In live memory:** The active K and V tensors for this history occupy `128 x 6 layers x 2 arrays x 128 dims x 4 B = 786,432 B` — exactly **`4,096x`** the file size at this handoff point. Reconstructing state costs time, and after recovery the model resumes using K and V normally. The continuation format assumes identical weights, identical arithmetic order, zero-based positions, and deterministic `argmax` selection.
- **Over the wire:** `176 B` travel in the replay request and the pending ID travels in the continuation request. Two 24-byte application headers bring the total sent toward the Lenovo to `224 B`. The acknowledgement and first token reply total `96 B` (application payload only, excluding IP/UDP/Ethernet framing, prior model upload, and diagnostic checks). The client unpacks the `.e18` file locally. Direct wire transfer of raw K/V was not timed here.

In the first run ([`handoff.py`](handoff.py)), after the Mac process exited, the Lenovo overwrote both K/V arrays and its scratch buffer and started from position zero. On return to the Mac, the same wipe occurred and a fresh Mac process received only the known IDs. Across the five golden references, one-way handoffs were also tested after `1, 7, 30, 64,` and `96` new tokens: out of `593` reference tokens, the Lenovo generated `395` after handoff, matching all five texts verbatim. Across all six transfers, all **`144/144`** valid K/V CRC32 pairs matched on both ends. Cross-architecture checks compare CRC32 checksums and token IDs; on the Lenovo itself, every valid KV byte is checked directly.

A second run using [`continue18.py`](continue18.py) split the workflow into three completely separate CLI invocations, linked solely by the three `.e18` files and pre-existing weights. Fixed width-4 needs no calibration pass. The [first-run log](results/handoff.json) stores per-segment text, token IDs, and checksums; [`verify.py`](verify.py) decodes all three `.e18` files and cross-checks them against that log.

## What Can Be Skipped (and Packed into Registers)

When past tokens are already known, only the state that can affect future tokens matters. Carrying forward the behavioral observability principle from Experiments 13 and 14 yields two concrete wins here:

1. **Skip the unobservable tail of layer 6 for known tokens.** Future tokens read only K and V from layer 6. Only input normalization, K/V projections, and RoPE rotation on K are required. Query projection, attention readout, output projection, and both feed-forward matrices of layer 6 cannot affect any subsequent token. This skips `1,081,344` of `7,077,888` ternary weights per known position (**`15.28%`**). Layers 1–5 still need their outputs for the next layer; the baseline already skipped vocabulary projection during prompt replay.
2. **Pack multiple known time positions into one AVX vector.** Each weight byte selects one of `243` five-trit combinations (`atg-radix`). Instead of looking up one scalar per position, we build a vector lookup table of 4 or 8 time positions simultaneously. Addition order per coordinate remains strictly unchanged. Causal attention still reads only positions up to the current step, even when later keys already reside in memory. Unknown future tokens remain strictly sequential.

[`lanes.inc`](lanes.inc) implements the vector lookup table; [`replay.c`](replay.c) implements execution ordering, mode switching, and hardware telemetry. [`build.py`](build.py) pulls the attention loop and baseline step directly from the bundled 15C source. Schedule generation and executed block counts are independently verified by a second implementation in Python.

## On-Chip Silicon Measurements (Intel Core i5-3470T, Zero-OS)

For identical token IDs and a single packed request, five modes are compared inside one running bare-metal image. Each row below is the median of 7 runs in milliseconds; the last column is the median of 7 paired `0 / AUTO` ratios.

| Known IDs | `0` · 15C step | `1` · pruned L6 | `4` · 4-wide | `8` · 8-wide | `AUTO` | Speedup |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.923 | 0.795 | 1.203 | 2.749 | 0.795 | 1.16x |
| 5 | 4.553 | 3.920 | 2.457 | 2.876 | 2.053 | 2.22x |
| 64 | 61.202 | 51.685 | 21.685 | 25.374 | 21.687 | 2.82x |
| 128 | 128.461 | 107.157 | 46.866 | 54.255 | 46.857 | 2.74x |
| 192 | 201.549 | 166.218 | 75.506 | 86.545 | 75.503 | 2.67x |
| 254 | 273.071 | 226.106 | 107.187 | 121.714 | 107.163 | 2.55x |

[All 21 lengths in CSV](results/measurements.csv) · [735 individual runs with input histories](results/run1/pairs.jsonl) · [pre-registered metrics](results/metrics.json) · [pre-measurement plan](PLAN.md) (local SHA-256 hash, no external timestamp).

**Width 4 beat width 8 across the board.** At width 4, four 256-entry lookup tables occupy `16 KiB` total, and the largest accumulator array takes another `16 KiB`. At width 8, both footprints double — exceeding the M92p's **`32 KiB` L1D cache**. That offers a plausible cache-capacity hypothesis (confirming the exact bottleneck would require hardware performance counters or intermediate widths). Across lengths `1..255`, the self-calibrated planner never selected width 8. At length 5, `AUTO` saved time by pairing one 4-wide block with one 1-wide step, whereas fixed width-4 ran one full block plus one partially occupied block.

### Pre-Registered Hypotheses

- **H1 passed:** Across all 8 measured lengths from `64` to `254`, median paired CPU speedup is **`2.55x - 2.82x`** (threshold: `> 1.5x`).
- **H2 passed:** Sum of `AUTO` medians is `554.399 ms` vs. `555.501 ms` for the per-length best fixed mode (**`99.80%`**, threshold `< 110%`). Because `AUTO` mixes block widths, it can beat fixed modes on non-multiples of 4. On lengths `1, 2, 7, 8, 16, 31, 63, 64, 96, 136, 224`, `AUTO` was slower than the best fixed mode by at most `0.22%` (indistinguishable from measurement noise).
- **H3 passed:** Across lengths `64..254`, median paired CPU package energy ratio (`0 / AUTO` via Intel RAPL Package) is **`2.59x - 2.97x`**. At `128` known IDs, package energy drops from `1,234.5 mJ` to `442.3 mJ` (**`~64%`** reduction). This covers CPU package energy during compute only (excluding inter-request idle, rest of chassis, and Mac). Very short runs are RAPL-quantized (occasionally `0`); at length `1`, `AUTO` median energy was slightly higher.
- **Exact state check passed:** In the primary suite (`21 lengths x 5 modes x 7 repeats`), **`311,377,920 / 311,377,920`** compared KV bytes matched with **`0` differences** (including repeated baseline self-checks). A [single-bit flip in token ID at position 11](results/run1/negative.json) produced **`197,996`** differing bytes. An additional [full-range sweep over all lengths `1..255`](results/coverage/lengths.jsonl) with fresh IDs compared width-4 and `AUTO` against baseline, adding **`401,080,320`** exact matching KV bytes (**`712,458,240` bytes total**, `0` diffs, using the original calibration).

### Calibration Cost

During [calibration](results/run1/tune.json), the chip benchmarks every occupancy of widths `1, 4, 8` at positions `0` and `192` using synthetic IDs (median of 3 warmed runs). The planner interpolates between `0` and `192`, holds cost constant past `192`, and solves shortest path via dynamic programming. Planning time is included inside every `AUTO` measurement.

One-time calibration cost **`345.633 ms` and `3.240 J`**. Adding calibration brings a single pass over all 21 lengths to `900.032 ms`, versus `555.909 ms` for fixed width-4 with zero calibration. Consequently, the simple CLI client defaults to fixed width-4: nearly all the gain comes from the vectorized time-in-registers kernel itself.

Lengths and modes are shuffled with a fixed RNG seed; 4 repeats use reference story text and 3 use independent random IDs. Before every mode, active K/V buffers are scrubbed with `0xa5` / `0x5a` patterns and position resets to zero. Reference snapshots, memory scrubbing, and verification sit outside the timed window; weights stay resident. TSC converts at nominal `2,900 MHz`. All measurements come from one machine and one model.

## End-to-End Wire Latency (Human Wait Time)

An auxiliary [wire benchmark](wire.py) starts from the same 128 known IDs plus 1 pending ID, preloaded model, and wiped KV context, measuring Mac wall-clock time until the first new token arrives back over Ethernet (1 warmup + 9 randomized repeats per method). Every run matched both the first new token ID and the resulting valid K/V state.

| Method (inside the same E18 image) | App requests | Median time to first new token |
|---|---:|---:|
| Original 15C client, token by token | 129 | `169.44 ms` |
| Single packed history, baseline compute | 2 | `130.91 ms` |
| Single packed history, `AUTO` | 2 | `49.29 ms` |

Collapsing 129 round-trips to 2 cut `38.5 ms`; the time-in-registers prefill cut another `81.6 ms` at the same request count, for **`3.44x`** total speedup over the wire. The [raw log](results/wire.json) preserves the warmup round marked `-1`. Timing excludes Mac process startup, tokenization, calibration, memory scrubbing, and diagnostic checksum RPCs.

**Continuous streaming decode:** The original 15C image produced [593 exact IDs at `839.0 tok/s`](results/original.json). After rebooting into E18, it produced [593 exact IDs at `821.6 tok/s`](results/rebooted.json) (total tokens divided by summed streaming wall times across the 5 golden prompts, excluding prefill). The **`2.1%`** slowdown is a single before/after reboot observation; its root cause remains open.

## Limits & Honest Boundaries

- `M92P_BITNET_V1` has `7,877,760` parameters (`2,267,088 B` file). Payload CRC32 `0x2a9820a4` hashes everything after the 64-byte header; SHA-256 hashes the full file. Identical continuation requires identical weights, deterministic arithmetic order, and deterministic token selection; stochastic sampling would also require carrying PRNG state.
- This demonstrates one *sufficient* portable continuation format — not a proof of minimum possible size, nor bit-exact agreement of all logits. Active inference still requires KV memory, and the test image also carries a reference KV copy for byte-exact auditing. L3 residency was not directly measured with PMCs.
- All performance variants ran bare-metal without an OS; this experiment does not separate bare-metal vs. Linux overhead. Speedup applies strictly to known-token prefill and does not predict scaling to larger models.
- `.e18` files store readable token IDs with CRC32 corruption detection only (no encryption or authentication). Client and UDP server target a single dedicated direct-link lab node with one active context at a time.

## Offline Verification & Reproduction

Run all commands inside this directory (`18-time-in-registers/`). The directory bundles upstream 15C sources, exported weights, client, and both PXE images. Only Python 3.9+ (and a C compiler for `--host`) is needed — zero external packages. Tested on Python 3.9.6 and Apple clang 21.0.0 (`arm64`).

```sh
shasum -a 256 -c MANIFEST.sha256
python3 -B verify.py
python3 -B build.py --host-only
build/host upstream/m92p_bitnet_v1.bin check
python3 -B verify.py --host
```

`verify.py` recomputes every metric from raw logs, checks RNG shuffles, packed inputs, and DP block schedules. Adding `--host` also recompiles and replays the stories and all 144 K/V CRC32 checksums locally on the host CPU. `python3 -B build.py` rebuilds the PXE images (different compilers may alter binary hashes; the recorded hardware run binds to [`results/boot.txt`](results/boot.txt), with separate logs for [TFTP transfer](results/transfer.log) and [model upload + regression](results/boot-model.log)).

### Continuation Without the Lenovo

```sh
python3 -B continue18.py --target mac --read results/story/1-mac.e18 --count 70 --out test-mac.e18
cmp test-mac.e18 results/story/3-mac.e18
```

### Live Cable Handoff (Requires Running M92p with E18 Image + Model)

```sh
python3 -B continue18.py --target mac --prompt 'Once upon a time, a little girl found a very old computer in a box.' --count 109 --out a.e18
python3 -B continue18.py --target lenovo --read a.e18 --count 43 --out b.e18
python3 -B continue18.py --target mac --read b.e18 --count 70 --out c.e18
cmp a.e18 results/story/1-mac.e18
cmp b.e18 results/story/2-lenovo.e18
cmp c.e18 results/story/3-mac.e18
```

### Re-Running Benchmarks on a Live Node

`python3 -B link18.py` verifies the service ID (`0x183a0001`) and model; after a cold RAM boot, run `python3 -B link18.py --load`. `build/time18.pxe` is `87,896 B` (`build/stock.pxe` is `38,552 B`), reached over direct UDP `10.92.0.1 -> 10.92.0.10:9292`.

```sh
python3 -B benchmark.py run2 7
python3 -B handoff.py handoff2.json
python3 -B wire.py wire2.json handoff2.json
python3 -B sweep.py coverage2
```
