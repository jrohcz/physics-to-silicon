# Experiments 20–27: How Much of the Past Must Survive

[Česká verze (původní přehled `VYSLEDKY-20-27.md`)](VYSLEDKY-20-27.md)

**What choice do you still want a human to have once the original events are gone?** Across eight connected experiments (`20` through `27`), we turn that question into exact memory bit counts, physical state-transition rules, synthesized logic gates, and a live 2-byte handoff from an Apple Silicon Mac mini (`arm64`) to a 2012 zero-OS Lenovo ThinkCentre M92p (`x86-64`) and back.

Fastest entry points: [two bytes between machines (`PREDANI.md`)](26-jeden-okamzik/PREDANI.md) · [the right to change your mind (`27/README.md`)](27-muzu-si-to-rozmyslet/README.md) · [standalone interactive HTML reader (`Dva-bajty.html`)](26-jeden-okamzik/Dva-bajty.html) *(opens locally with no server: choose `little` and `box`, first leave both at `4` and click "Dokončit se čtyřkami", then step back and set `box` to `20`)*.

---

## The Decisive Example (Experiment 27)

The number of allowed future revisions is fixed at handoff time. All 18 choices have already been made. After handoff, a human may ask which word the trained BitNet b1.58 model from Experiment 15C/17 selects after ` and farmer`, and may then revise an earlier choice and ask again (without changing the surface prompt itself):

| What the human is still permitted to do | Distinguishable pasts | Minimum fixed-width message |
|---|---:|---:|
| Read the answer only | `2` | **`1 bit`** |
| Optionally revise `1` earlier choice | `10,832` | **`14 bits`** |
| Optionally revise a `2nd` time | `134,948` | **`18 bits`** |
| Revise arbitrarily many times | `262,144` | **`18 bits`** |

Seventeen bits hold only `131,072` values — after two allowed revisions, `3,876` states would already be missing (though some histories can still merge). Under arbitrary revisions, **not a single pair of distinct histories can merge**: `had` occurs an odd number of times, whereas any non-trivial indistinguishability symmetry under shared revisions would pair up all positive answers.

Combining `18` stored bits with a physical limit of **at most one bit flip per revision** forces a strikingly rigid physical wiring: **every human choice must control the exact same dedicated physical switch** (up to labeling and orientation). [Experiment 27](27-muzu-si-to-rozmyslet/README.md) proves this via state squares; fixed combinational wiring between the switches and output then computes the answer without storing the neural network weights.

---

## The Eight Experiments

| Experiment | What we tried to eliminate | Exact boundary we hit |
|---|---|---|
| **[20 · Six Bits](20-sest-bitu-minulosti/README.md)** | The 64-variant (`147,906,560 B`) weight bank from Experiment 17 | The entire `147.9 MB` weight bank vanished. Returning to a single shared weight set required **`0`, `1`, or `6` bits** depending strictly on the allowed future queries. |
| **[21 · The Moment](21-ktery-okamzik-zmizel/README.md)** | Individual choices made during the same read | The choice at the start marker disappears. With rich enough continuations, `18` subsequent choices force **`18` bits**. The zero-OS Lenovo verified **`131,073`** distinguishable paths across **`2,164,256`** responses. |
| **[22 · One Move](22-jeden-pohyb/README.md)** | Rewriting multiple memory locations at once | `6` bits suffice to *name* 64 options, but freely switching to *any* of the 64 options in a single physical move forces exactly **`63` binary positions**. |
| **[23 · Forgetting](23-jeden-bit-zapomneni/README.md)** | Leftover traces of earlier paths in memory | With `63` positions, distinct histories cannot be synchronized by a common sequence of legal moves. With **`64`**, they can (demonstrated constructively in `230` steps). |
| **[24 · A New Question](24-kdy-zmizela-minulost/README.md)** | Differences among five partially read stories | Adding a single binary future question while keeping existing codes intact costs up to **`3` extra bits**; re-deriving the entire code with known phase still fits in **`16` bits**. |
| **[25 · Order](25-poradi-udalosti/README.md)** | One bit of working memory while streaming 18 choices | Under *no* fixed single-choice streaming order does a single byte (`8` bits) suffice — at least **`5` states** are missing. |
| **[26 · Shared Moment](26-jeden-okamzik/README.md)** | Mandatory waiting between two choices | Allowing a single simultaneous pair (positions `7` and `18` in a given order) drops the required width from `9` to **`8` bits** (with external phase) and from `11` to **`10` bits** (self-delimiting), verified in a live **2-byte Mac ↔ zero-OS Lenovo ↔ Mac** handoff. |
| **[27 · Revision](27-muzu-si-to-rozmyslet/README.md)** | Old choices after the final answer is ready | Even the *right* to revise brings them back (`1 -> 14 -> 18` bits). Under unlimited revisions, whether the answer must also remain directly wired to a single stored bit changes the machine itself. |

*(Note: Experiments 25 and 26 measure live handoff while original choices are still arriving; Experiment 27 hands off after all choices are complete. Channel width, physical bit-flip budgets, and fixed-rule size are distinct quantities and must not be conflated.)*

---

## Method: Deriving a Machine from Future Observables

1. Specify what the human can observe and which interventions remain open (including whether elapsed time is observable).
2. Feed the exact same future to two candidate pasts; a single differing required observation proves the machine must separate them now.
3. Merge only pasts whose promised future answers match identically; their quotient label is everything that must cross the wire when rules are shared.
4. Check which physical transitions matter allows — counting states alone is not enough when valid single-step paths must connect them.
5. Hand the label to a second machine, supply the next choice only afterward, and flip one assumption at the end to witness what cannot be recovered once discarded.

Built directly on [Experiment 13 (`calendar-from-behavior`)](../13-calendar-from-behavior/README.md), [Experiment 14 (`state-geometry`)](../14-state-geometry/README.md), and the 64-variant BitNet construction in [Experiment 17 (`zero_os_cortical_rup.c`)](../17-cortical-rup-silicon/payloads/zero_os_cortical_rup.c#L747-L765).

---

## What Was Physically Verified (and Honest Scope)

- The original BitNet b1.58 model ran on both Apple Silicon (`arm64`) and bare-metal Lenovo M92p (`x86-64`). The full ` and farmer` response table was generated on the Mac, with selected witnesses replayed on the Lenovo by the original model. Derived receivers then passed **all** prescribed cases on both CPUs; later zero-OS Lenovo images ran **without any neural-network weights at all**.
- FPGA gate synthesis and gate-level checks were run offline (`iCE40`); no physical FPGA board was wired.
- The fixed ` and farmer` slice is an intentional bounded domain. Rules, input access, and test rigs carry separate costs. This is not general LLM compression, a general replacement for programming, or measured power savings on an unbuilt ASIC. Every exact bound applies strictly to the contract stated in its experiment folder.
- [Hardware status log after measurement (`STAV-LENOVO.md`)](STAV-LENOVO.md) · Each subfolder (`20-*` .. `27-*`) contains its own `README.md`, `PLAN.md`, `RUN.md`, C/Python/Verilog sources, and raw logs.

## Offline Verification (No Hardware Required)

Run inside this directory (`20-27-how-much-past-must-survive/`):

```sh
# Full offline verification of all 8 experiments (20-27) + all SHA-256 checksums
python3 -B overit.py

# Checksums only (fast)
python3 -B overit.py --jen-soubory

# Full rebuild of C calculations + Node.js interactive reader tests (requires clang + node)
python3 -B overit.py --plne
```
