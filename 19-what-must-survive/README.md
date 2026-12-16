# Experiment 19: What Must Survive

[Česká verze (původní dokument)](README.cs.md)

**How much information about the past must cross to a second computer when a human decides the next action only afterward?**

Running on an Apple Silicon Mac mini (`arm64`) and a 2012 Lenovo ThinkCentre M92p Tiny (Ivy Bridge, `x86-64`, single core, zero-OS PXE RAM boot), we reuse the exact [BitNet b1.58 model from Experiment 15C](../15-zero-os-x86-datacenter/README.md). Experiment 18 reconstructed model state from the verbatim token-ID history (`192 B`). Here we ask whether the history itself can be shorter, what else the receiver must know, and what reconstruction costs in time and energy. December 15, 2026.

[How to reproduce](RUN.md) · [Pre-measurement plan](PLAN.md) · [Audited summary](results/summary.json) · [Standalone model-free machine](machine.py) · [29-byte story file](results/files/story-0.e19)

---

## The Space That Only Matters After 241 Tokens

Consider two possible pasts. The first starts after BOS with `Let` (ID `958`). The second has a single leading space before the same word: ` Let` (ID `1273`). From there, we always take greedy `argmax`.

In both runs, the model writes a story about visiting a zoo. **All 254 subsequent token IDs are identical** up to the interface limit (EOS has not been reached yet). To a reader who only observes the uninterrupted automatic continuation, the distinction between the two beginnings can be completely forgotten.

Now let the model emit the first `241` shared tokens, and allow one human intervention before the next step:

| Initial token | Next ID without intervention | Next ID after inserting ` to` (`269`) |
|---|---|---|
| `Let` (`958`) | ` Tom` (`501`) | ` Tom` (`501`) |
| ` Let` (`1273`) | ` Tom` (`501`) | ` Lily` (`363`) |

We prepared two independent `18 B` continuation files ([`0.e19`](results/fork/0.e19) and [`1.e19`](results/fork/1.e19)), each storing only a single deviation from model predictions. In both cases, the zero-OS Lenovo scrubbed its active KV cache, reconstructed the history, and reproduced both answers verbatim, along with the remaining `13` automatic tokens ([direct post-recovery measurement](results/fork.json)).

### Why the Exact Lower Bound Here Is 1 Bit

For this pair, let the model, both candidate pasts, the current step, and the allowed actions be public knowledge; only the difference between runs is transmitted.
- **Without intervention:** **`0` bits** suffice — the receiver can always pick the same starting past.
- **With one allowed insertion of ` to` at step `241`:** a 0-bit receiver would have to emit two different answers for the same query. Therefore **at least `1` bit** must survive — and `1` bit suffices (selecting the start token). Practical `.e19` files above are general-purpose and include a header.

Across both architectures, we scanned all `253` positions (`t = 0..252`) and `16` probe insertions: out of `4,048` paired tests, outputs differed in `111` cells across `70` positions. For ` to` (`269`) alone, splits occurred at steps **`7`, `29`, and `241`** — meaning every insertion of ` to` across steps `30..240` agreed identically. Under these single-intervention rules, that 1 bit must be kept alive through step `241` inclusive and may be safely discarded from step `242` onward.

[Mac grid of all answers](results/depth.json) · [Lenovo x86 replay of every point](results/depth_x86.jsonl) · [Initial physical witness check](results/physical_witness.json)

*(This witness pair was intentionally searched after initial 8-step probes via [`classes.py`](classes.py) and [`witness.py`](witness.py); it is an existence proof, not a frequency estimate for generic text.)*

---

## Exact Information Cost of Future Choice

Now take all `2,044` single-token histories `[BOS, x]` for `x = 4..2047`. After handoff, one query arrives: the receiver either returns the next token directly, or inserts one chosen probe ID and returns the token after it.

Each `x` maps to a row of answers across all allowed queries. Let $R$ be the number of distinct behavioral rows. Distinct rows require distinct transmitted codes; identical rows can be merged into one equivalence class. For fixed-width messages, the exact minimum is **$\lceil \log_2 R \rceil$ bits**:

| Allowed choices after handoff | Distinct classes $R$ | Exact minimum | Sender table | Receiver table | Full file (+8 B header) |
|---|---:|---:|---:|---:|---:|
| Next token only | `310` | `9 bits` | `2,300 B` | `427 B` | [`2,735 B`](tables/1.bin) |
| Plus `.` | `547` | `10 bits` | `2,555 B` | `1,505 B` | [`4,068 B`](tables/2.bin) |
| Plus `,` | `1,043` | `11 bits` | `2,811 B` | `4,303 B` | [`7,122 B`](tables/3.bin) |
| No intervention or 1 of 16 probe IDs | `1,920` | `11 bits` | `2,811 B` | `44,880 B` | [`47,699 B`](tables/17.bin) |

Already `1,043` classes exceed $2^{10} = 1,024$, while `x` itself fits in `11` bits — fixing **`11` bits** as the exact answer for any richer single-step interface containing the first three choices. (Reading 3 uninterrupted tokens alone already separates `1,086` classes.)

The [Mac (`arm64`)](results/native.txt) and [Lenovo (zero-OS `x86-64`)](results/answers.jsonl) agreed on all **`49,056`** token IDs (including 8 automatic steps per input). [`compile19.py`](compile19.py) compiles those observations into four standalone binary machines, and [`machine.py`](machine.py) executes them **without the neural network weights at all** — exhaustively verified across all `34,748` combinations ([partitions & class witnesses](results/partitions.json)).

---

## From 192 Bytes Down to 29 Bytes

In [Experiment 18's `1-mac.e18`](reference/1-mac.e18), there were `20` prompt IDs (including BOS) and `109` generated IDs — `128` decisions after BOS. Instead of storing all `128` IDs verbatim, we let the shared model predict each step and record **only deviations from the model's own prediction**. There are only `8` deviations (positions `6, 9, 11, 12, 13, 16, 17, 18` — all inside the prompt).

- A **12-byte header** stores format magic, model CRC32, length $n$, verbatim prefix length $j$, deviation count $k$, and last deviation position $e$.
- Given fixed $(n, j, k, e)$ with $k > 0$, choosing the remaining $k-1$ deviation positions out of $e-j-1$ and one of `2,047` non-predicted tokens at each deviation gives $\binom{e-j-1}{k-1} \times 2047^k$ possibilities, encoded via Cover's enumerative coding.
- For the story at $j = 0$, $\binom{17}{7} \times 2047^8$ fits in **`103` bits** (`13 B` padded) + `12 B` header + `4 B` CRC32 = **[`29 B` (`story-0.e19`)](results/files/story-0.e19)**.

From `29 B` plus the shared model (`2,267,088 B`), the receiver reconstructs all `129` known IDs and the remaining `66` outputs through EOS verbatim. Five additional 96-token stories compressed to `16, 27, 26, 25, 26 B` (in the first, the model even predicted the prompt itself); three mid-story edits yielded `26` deviations (`63 B`); a random control required the full `192 B` ([all cuts & sizes](results/files/sizes.json)).

### The Time, Wire & Energy Trade-Off (Intel Core i5-3470T, Zero-OS)

We built a direct bare-metal decoder ([`native19.c`](native19.c)) running on the zero-OS x86-64 Lenovo so reconstruction happens on-chip without per-token network round-trips:

| Verbatim IDs after BOS ($j$) | File size | Sent (app) | Returned (app) | Restore only | To first new ID | CPU package energy (RAPL) |
|---:|---:|---:|---:|---:|---:|---:|
| `0` | `29 B` | `53 B` | `48 B` | `150.64 ms` | `151.82 ms` | `1,471 mJ` |
| `19` | `43 B` | `67 B` | `48 B` | `136.72 ms` | `137.94 ms` | `1,334 mJ` |
| `43` | `76 B` | `100 B` | `48 B` | `118.14 ms` | `119.38 ms` | `1,156 mJ` |
| `75` | `120 B` | `144 B` | `48 B` | `92.51 ms` | `93.65 ms` | `900 mJ` |
| `107` | `164 B` | `188 B` | `48 B` | `65.72 ms` | `67.01 ms` | `641 mJ` |
| `128` | `192 B` | `216 B` | `48 B` | `47.58 ms` | `48.72 ms` | `454 mJ` |

Known verbatim tokens run through Experiment 18's 4-wide AVX prefill; predicted/reconstructed tokens must run sequentially step by step. **Compressing `192 B` to `29 B` costs roughly `3x` the restoration time and CPU package energy.** Under a `100 ms` latency budget on this table, the shortest viable file is `120 B`, not `29 B`. Verbatim history wins on fast local links when latency matters; `29 B` wins when storing many dormant states and waking few.

Across `195` on-chip checks against the Experiment 15C reference step, **`149,876,736`** valid KV bytes were verified with **`0` differences** ([client-driven log](results/costs.jsonl), [on-chip RAPL log](results/onchip.jsonl), [direct continuation](results/direct.json)). Medians of 7 shuffled runs after 1 warmup; energy is Intel RAPL Package on the Lenovo during compute only.

---

## Two Fundamental Limits of Exact Recovery

1. **Identical text can hide distinct token-ID histories.** For *"Once upon a time, a little girl found a very old computer in a box."*, splitting `Once` into `On` + `ce` versus splitting ` girl` into ` g` + `irl` produces two valid 21-token histories decoding to the exact same string and ending on the same period — yet one continues with ` She` and the other with ` It` ([`results/same_text.json`](results/same_text.json)).
2. **Identical token IDs do not fix the future when a stochastic controller carries hidden state.** Using a fully enumerated 16-bit seed controlling 16 binary top-2 choices ([`sampler.py`](sampler.py)), `256` of `65,536` seeds produce identical first `8` choices, token IDs, and all `12` K/V CRC32 checksums — yet diverge into **`163` distinct continuations** over the next `8` steps (e.g., seeds `1158` and `417` agree completely before handoff, then pick ` inside` vs. ` in`). Distinguishing them exactly requires **`8` extra bits** beyond the shared history ([Mac data](results/sampler.json), [Lenovo verification](results/onchip_samples.json)).

---

## Takeaway, Lineage & Limits

**Under shared rules, exactly enough information must survive to distinguish pasts for which some permitted future interaction demands a different output.** That single statement reconciles `0` bits (no intervention), `1` bit (delayed ` to` at step 241), `9–11` bits (exact single-query behavioral quotient), and `29 B` (full story reconstruction) without contradiction.

- **Literature context:** Distinguishing states by future experiments goes back to [Edward F. Moore (1956)](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf); stochastic predictive sufficiency to [Shalizi & Crutchfield](https://csc.ucdavis.edu/~cmg/papers/cmppss.pdf); deviation logging to [deterministic replay (Dunlap et al., OSDI 2002)](https://www.usenix.org/legacy/event/osdi02/tech/full_papers/dunlap/dunlap_html/index.html); combinatorial indexing to [Cover's enumerative coding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf). Our contribution is the concrete cross-architecture realization, auditable witnesses, and measured time/energy trade-off on bare metal.
- **Scope & limits:** Pre-registered `H1–H4` all passed (`PLAN.md` has a local SHA-256 hash without external timestamping). Results hold for this specific BitNet export, arithmetic ordering, and bounded horizons on one physical M92p.

## Offline Verification

```sh
shasum -a 256 -c MANIFEST.sha256
python3 -B verify.py
```
