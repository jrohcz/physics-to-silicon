# First contact · Experiments 28 and 32

[Český průvodce](lab/README.md) · [Přenos dvěma bity](lab/PRENOS.md) · [Offline demo in English and Czech](two-bits.html) · [Original downloads](#downloads)

**Can a second machine pick up a conversation from two bits, even when the first machine learned the wrong rule?**

We ran a small world on a 2012 Lenovo ThinkCentre M92p. A stone moved through simulated water. Two physical CPU cores took turns changing how much work they did and reading their own temperature sensors. In one run a question arrived incorrectly during training. The selected stone movements carried a distinctive mistake into the test.

We kept the mistake. We then fixed every stone in place and asked the same questions by making it rain. The new system reproduced **all 96 held-out answers, including the same four errors**. You can interrupt the first system, throw away its grid, and resume the second with the answers it *would* have given to each possible next question.

## Try it in a minute

Download [two-bits.html](https://github.com/jrohcz/physics-to-silicon/raw/refs/heads/main/28-32-first-contact/two-bits.html) and open the saved file in a browser. Change the opening question and watch the same string of ones yield opposite answers. Both grids run locally. No network, server or installation is needed.

Or use the original Python players from this directory. The examples below work offline with Python 3.9 or newer.

```sh
cd lab
python3 -B bezcasu.py --soubor results/rain/echo/replay/8d54aa.dest
python3 -B bezcasu.py prenos '@10 11111111'
python3 -B bezcasu.py prenos '@01 11111111'
```

| Starting point | Next questions | Answers | State to send next |
|---|---|---|---|
| Calm water, three-byte example `8d54aa` | `1111` | `0101` | `@00` |
| `@10` | `11111111` | `01010101` | `@00` |
| `@01` | `11111111` | `10101010` | `@01` |

To obtain `@10` yourself, run `python3 -B rytmus.py results/language/00/rytmus.bin` inside `lab/`. Enter `0`, press Return, then enter `@`. Close it and use the first `prenos` example above on another computer. To come back, start the stone player again, enter `@00` on its own line and then `1111`. It should answer `0101`.

## What crosses the boundary?

At the moment of interruption, ask question `0` on one copy of the water and `1` on another. Keep the two answers in that order. The receiver uses three days of rain to prepare a compatible grid. Each new question changes it.

| Two answers | Preparation | After asking 0 | After asking 1 |
|---|---|---|---|
| `00` | `FFB` | `10` | `01` |
| `01` | `BBB` | `10` | `00` |
| `10` | `FBF` | `11` | `01` |
| `11` | `BBF` | `11` | `01` |

Here `B` and `F` name two inlets. In the rain program `8d54`, `0` means `BFBBF` and `1` means `FB`. After the last day of a question, **absence** of a wavefront at F3 gives a one. The stone program reads a wavefront at D8 instead. The table summarizes the calculations. The [stone](lab/rytmus.py) and [rain](lab/bezcasu.py) players compute the waves.

**Why exactly two bits?** All four pairs are reachable. Any two differ on at least one next question, which can be chosen after the handoff. A fixed-width message without side information must distinguish four cases. For sufficiency, [the checker](lab/most.py) follows both questions from every compatible pair of complete fields. All [28 transitions](lab/results/rain/echo/transfer/assessment.json) agree on the answer and end in another compatible pair. By induction the agreement holds for every finite continuation under these rules.

The two bits count the **changing history** of the first learned dialogue. Both sides already have the geometry, update rules, question alphabet, readouts and conversion procedure. The eight-byte stone program, the rain setup, transport headers and future questions cost extra. The conclusion depends on which actions and observations the receiver is allowed. Reconstructing the original grid would be a different task.

## What we measured

The water is a simulation on an 8 × 8 grid with 15 stones, four nearest neighbours and two recovery steps after a wavefront. The processor, changes in load and temperature readings are physical. The M92p ran our code without a host OS. The Mac mini collected records, searched for translations and checked the results.

| Test | Observation | Where to check |
|---|---|---|
| 32 · Search | Selecting for varied responses found all 16 Boolean functions in 21 of 128 lineages. Random walks and fresh random grids each found 0 of 128. | [Plan](lab/PLAN32.md) · [Search](lab/results/evolution/search.json) |
| 32C–E · Memory | One movable stone could read all 16 functions and realize all 256 maps of four memory states. A separate nondestructive read survived one million hardware repetitions. Its finite proof covers 44 states and 88 transitions. | [Proof](lab/vlny.py) · [Rewrites](lab/results/register/assessment.json) |
| 28A–C · Feedback | Live feedback recovered 16 of 16 hidden rules, replay 0 of 16. Adaptive probing predicted 956 of 1,024 answers, repeated probing 521. A periodic schedule yielded 1,920 of 1,920 predictions, shuffled controls 967. | [A](lab/results/contact/series.json) · [B](lab/results/inquiry/series.json) · [C](lab/results/seasons/series.json) |
| 28D · False contact | Three controls ran without a human. One scored 8 of 8 on a constant rule while the sensor agreed only 5 times. The proposed human trial remains open. | [Controls](lab/results/lab-controls/) · [Plan](lab/PLAN28D.md) |
| 28E · Delayed choice | After 15 h 33 min with snapshots held in RAM, the question was chosen. Live feedback yielded 256 of 256 correct answers on the old snapshots, the control 136. | [Results](lab/results/old-water/series.json) · [Timeline](lab/results/old-water/chain.json) |
| 28F · Dialogue | The receiving core got 735 of 768 intended answers. Against the questions actually sensed, the simulated water scored 764 of 768. All four misses came from run 00. | [Eight runs](lab/results/language/series.json) · [Training error](lab/JEDNICKA.md) |
| 32F–H · Rain | The first translation handled seven of eight learned rules. A follow-up search changed the observation point and found `8d54` for the remaining rule. | [Original result](lab/results/rain/speech/assessment.json) · [Follow-up](lab/DODATEK32H.md) · [Replay](lab/results/rain/echo/replay/assessment.json) |
| Handoff | We sealed the two answers at 97 cut points before drawing the shared suffix. Lenovo processed 194 requests with eight distinct payloads. All 2,134 answer comparisons matched. | [Plan](lab/PLAN-PRENOS.md) · [Sealed record](lab/results/rain/echo/sealed.json) · [Draw](lab/results/rain/echo/transfer/draw.json) · [Return](lab/results/rain/echo/return.json) |

The two cores shared a package and timing protocol. We supplied the learning procedure, timing, search criteria and readouts. The sensor tests leave room for multiple physical mechanisms. The hardware comparisons reuse states and suffixes. Treating them as 2,134 independent trials would overstate the evidence. The finite proof and the hardware replay answer different questions.

## Reproduce the checks

From the `lab/` directory, choose the level you want. The first command is a small standalone proof. The second checks the records and hashes on a little-endian machine. The third adds native replays, tests and a byte-for-byte rebuild of six boot images with the matching compiler.

```sh
python3 -B vlny.py
python3 -B overit.py
python3 -B overit.py --native --tests --rebuild
```

The historical builds used Apple Clang 21.0.0 (`clang-2100.4.1.1`). On other toolchains omit `--rebuild`. See the [verification guide](lab/OVERENI.md), [detailed results](lab/PODROBNOSTI.md), [source snapshots](lab/origin/), [build manifests](lab/build/), [raw measurements](lab/results/) and [SHA-256 inventory](lab/SHA256SUMS). The 20 plan and amendment hashes identify the preserved documents. They do not independently establish a time of creation.

To check the [browser implementation](two-bits.html) against the original records, run `node verify-demo.mjs` from the directory above `lab/` with a current Node.js installation. The [test](verify-demo.mjs) compares the computed fields with the original 162 stone snapshots and the rain readouts across all 194 handoff requests. It uses only built-in modules.

**Hardware boundary.** All checks above are offline. `LENOVO.command`, `KAMEN.command` and `KONTAKT.command` target the dedicated lab setup. `lab_start.py` is specific to its external PXE and power controller and can restart that machine. No controller credentials, personal runs or recovery images are included.

## Downloads

| File | Contents | Integrity |
|---|---|---|
| [Full research archive](https://github.com/jrohcz/physics-to-silicon/raw/refs/heads/main/28-32-first-contact/downloads/pokusy-28-32.zip) · 50,789,344 B | The original `28-32-prvni-kontakt/` directory, identical in content to [lab/](lab/). All 2,030 files and `SHA256SUMS`. | [SHA-256](downloads/pokusy-28-32.zip.sha256) |
| [Stone player](https://github.com/jrohcz/physics-to-silicon/raw/refs/heads/main/28-32-first-contact/downloads/osm-bajtu.zip) · 7,478 B | All eight learned rhythms, eight bytes each, with their offline player. | [SHA-256](downloads/osm-bajtu.zip.sha256) |
| [Rain player](https://github.com/jrohcz/physics-to-silicon/raw/refs/heads/main/28-32-first-contact/downloads/ctyri-bajty.zip) · 6,417 B | Eight tiny input files, including `8d54aa`, and a standalone Python player. | [SHA-256](downloads/ctyri-bajty.zip.sha256) |

The English guide and [browser version](two-bits.html) live alongside the original archives. The browser recomputes the handoff from the first learned rhythm. The physical measurements are preserved in `lab/`.
