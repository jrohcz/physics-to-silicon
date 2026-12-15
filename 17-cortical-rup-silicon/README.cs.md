# Experiment 17: L3-Stránkovaná Kortikální Banka (504M) & Samoverifikující se RUP Křemík (3-Čipový Organismus)

*([English version: `README.md`](README.md))*

> **Spojení tří fyzických architektur (`x86-64 AVX` + `RISC-V RV32I` + `Xtensa LX106`) bez operačního systému, bez TCP/IP, bez Z3 v důvěryhodném jádře a bez přepisování flash paměti.**

Tento experiment přímo navazuje na zjištění z [`05-from-physics/geometry/radix/`](../05-from-physics/geometry/radix/README.md), [`06-polymorphic-device/`](../06-polymorphic-device/README.md), [`08-proof-carrying-silicon/`](../08-proof-carrying-silicon/README.md), [`12-overnight-verdict/`](../12-overnight-verdict/AUDIT.md), [`14-state-geometry/`](../14-state-geometry/README.md) a [`15-zero-os-x86-datacenter/`](../15-zero-os-x86-datacenter/README.md) a skládá z nich jeden živý tříčipový systém připojený k Macu mini:

1. **Část 1 — L3-Stránkovaná Kortikální Banka na holém křemíku (`Lenovo M92p`, `i5-3470T`, `504,3M` parametrů):**
   - Místo jednoho monolitického modelu, který na každém tokenu naráží do paměťové zdi DDR3 (`761,74 pJ/B` z Experimentu 15A), držíme ve fyzické DDR3 paměti (`141,05 MiB` z `4 GiB` RAM, `47×` více než kapacita L3 cache) banku **64 specializovaných `atg-radix` (`5 tritů/bajt`, $3^5 = 243 \le 256$) kortikálních sloupců** (`64 × 2 311 040 B = 64 × 7,88M = 504,3M` ternárních + int8 parametrů).
   - Aktivní specialista (`2,204 MiB`) se z chladné DDR3 natáhne unrollovanými 256bitovými AVX instrukcemi (`vmovaps`) přímo do **`3 MiB` L3 cache** (`OP_CORTICAL_PAGE_IN = 20`) za naměřený medián `319,9 µs` (`7,22 GB/s`, `3,475 mJ` RAPL) a následně generuje tokeny **100 % uvnitř L3 cache** (`OP_L3_BENCH = 21` / `OP_LLM_BURST = 15`), přičemž kernel přímo na křemíku měří kontrast proti per-token DDR3 thrashingu přes všech 64 sloupců (`OP_THRASH_BENCH = 22`).
2. **Část 2 — On-Chip Ring-0 RV32I Bit-Blaster & RUP UNSAT Verifikátor (Zero-Z3 TCB):**
   - V Experimentu 08 běžel Z3 SMT solver na hostitelském Macu (~50 MB C++ binárka mimo křemík). Zde jsme **přímo do 52,38KiB Zero-OS bare-metal kernelu M92p** ([`rv32i_rup_gate.h`](payloads/rv32i_rup_gate.h)) zabudovali deterministický 32bitový RISC-V (`RV32I`) symbolický DAG bit-blaster se strukturním hashováním hradel (CSE) a 2-watched-literal **Reverse Unit Propagation (RUP)** verifikátor důkazů nesplnitelnosti (`UNSAT`).
   - M92p po čistém UDP (`10.92.0.10:9292`) přijme **nedůvěryhodný surový strojový kód RV32I + RUP důkaz**, sama v Ring-0 křemíku sestaví CNF formuli pokrývající **všech $2^{128}$ 32bitových vstupních čtveřic**, ověří paměťovou bezpečnost (`64 B` aréna), ukončení, **imunitu vůči ESP32-C3 `sw + ID-trap` hardwarovému PMP bypassu** (objev z [`12-overnight-verdict`](../12-overnight-verdict/AUDIT.md)) i **úplnou funkční specifikaci** (včetně exaktní **multimnožinové permutace** pro 4prvkovou třídicí síť, která poráží nulovací podvod z Break 3!).
   - Pouze pro matematicky dokázaný binární kód vystaví Ring-0 křemík M92p certifikát `CRC32`, načež se tentýž strojový kód vykoná nativně na **ESP32-C3 (`160 MHz`, RISC-V U-mode PMP + HW SHA-256)** a živá telemetrie všech tří čipů se vykreslí na **128×64 SSD1306 OLED displeji čipu ESP8266EX**.

---

## Architektura 3-Čipového Organismu

```
                     ┌──────────────────────────────────────────────────────────┐
                     │        Lenovo ThinkCentre M92p (i5-3470T @ 2.90 GHz)     │
                     │     exp17_cortical_rup.pxe = 53 632 B (52,38 KiB, 0 OS)  │
                     │                                                          │
   1 GbE Raw UDP     │  [Část 1] 64× 2,204 MiB DDR3 Kortikální Banka (504,3M)   │
  10.92.0.10:9292    │           ──(AVX-256 vmovaps ~320 µs)──► 3 MiB L3 Slot   │
 ┌─────────────────► │                                                          │
 │                   │  [Část 2] Ring-0 RV32I Bit-Blaster + RUP UNSAT Brána     │
 │                   │           (2^128 vstupů, C3 PMP guard, multiset sort4)   │
 │                   └───────────────────────────┬──────────────────────────────┘
 │                                               │ Ring-0 RUP ACCEPT + CRC32
 │  ┌────────────────────────────────────┐       ▼
 └──┤   Mac mini Orchestrátor (stdlib)   ├──────────────► ESP32-C3 (/dev/cu.usbmodem1101)
    │  scripts/run_3chip_organism.py     │   USB-JTAG     08/monitor.bin @ 160 MHz U-mode PMP
    │  + cdcl_rup_prover.c (0 pip deps)  │                (0 VM, 0 OS, 0 reflash, HW SHA-256)
    └─────────────────┬──────────────────┘
                      │ Verifikovaný PD6\x01 OLED + LED paket (1 066 B)
                      ▼
            IdeaSpark ESP8266MOD (/dev/cu.usbserial-3120)
            06/receiver.bin + 128×64 SSD1306 OLED živý verdikt
```

---

## Obsah Složky

- [`payloads/rv32i_rup_gate.h`](payloads/rv32i_rup_gate.h) — Freestanding C99 hlavička sdílená beze změny mezi Ring-0 kernelem na M92p a hostitelským CDCL proverem (`0 libc`, `0 malloc`, strukturní CSE hash tabulka pro `AND2`/`XOR2`/`MUX`, symbolické 16cestné `lw`/`sw` MUX/DEMUX stromy, ESP32-C3 `sw+trap` PMP guard, exaktní 4prvková multimnožinová permutace přes sčítání bitových vah `popcount4` a 2-watched-literal RUP BCP verifikátor).
- [`payloads/zero_os_cortical_rup.c`](payloads/zero_os_cortical_rup.c) — Zero-OS 64bitový x86-64 AVX bare-metal server (`IP 10.92.0.10`, `UDP:9292`, AMT-safe DMA ovladač pro Intel 82579LM, 64sloupcová DDR3→L3 kortikální banka `M92P_BITNET_V1` + Ring-0 RUP brána + měření cyklů `RDTSC` a energie `RAPL MSR 0x611 / 0x639`). Všechny velké struktury jsou alokovány přes `arena_alloc()` od `64 MiB` fyzické DDR3 výše (`.bss` má jen `384 B`).
- [`scripts/cdcl_rup_prover.c`](scripts/cdcl_rup_prover.c) — Samostatný bezknihovní C99 1-UIP CDCL SAT solver s MSB-first VSIDS prioritou, rekurzivní minimalizací konfliktních klauzulí, Lubyho restarty a zpětným (cone-of-influence) ořezávačem RUP důkazů. Při porušení bezpečnosti nebo specifikace vrací konkrétní **128bitový protipříklad** `DATA_BASE[0..3]`.
- [`scripts/synthesize_and_prove.py`](scripts/synthesize_and_prove.py) — Čistě Pythonový RV32I syntezátor 3 platných úloh (`telemetry4_rup`, `sort4_multiset_rup`, `clamp_affine_rup`) a 4 nepřátelských red-team útoků (`atk_c3_pmp_sw_ecall`, `atk_oob_dynamic_store`, `atk_vacuous_zero_sort`, `atk_forged_rup_cert`).
- [`scripts/build_pxe.py`](scripts/build_pxe.py) — Cross-kompilátor holého x86-64 AVX PXE obrazu `exp17_cortical_rup.pxe` (`53 632 B = 52,38 KiB`, pod `64 KiB` hranicí 16bitových PXE ROM).
- [`scripts/run_3chip_organism.py`](scripts/run_3chip_organism.py) — Kompletní orchestrátor 3 čipů (16paketové klouzavé UDP okno pro ~50ms upload přes 1 GbE, automatická detekce `pyserial` nebo vestavěný macOS POSIX `termios`/`ioctl` UART fallback, `z3` nebo deterministický `PD6` verifikátor a plný režim `--offline`).

---

## 1. Offline Ověření (Kdekoliv bez připojeného hardwaru)

Nepotřebuje žádný `pip install` — pouze standardní `python3`, systémové `cc` a `clang`:

```bash
python3 17-cortical-rup-silicon/scripts/run_3chip_organism.py --offline
shasum -a 256 -c 17-cortical-rup-silicon/SHA256SUMS
```

Co `--offline` ověří:
1. Zkompiluje `exp17_cortical_rup.pxe` (`53 632 B = 52,38 KiB < 64 KiB`).
2. Vyextrahuje C engine 64sloupcové kortikální banky přímo ze `zero_os_cortical_rup.c`, ověří `sizeof(cortex_slot_t) == 2 311 040 B` (`141,05 MiB` pro 64 sloupců), provede thrashing přes sloupce `1..63`, stránkuje zpět `Slot 0` a zkontroluje **`593/593` bitově identických zlatých tokenů** modelu `m92p_bitnet_v1.bin` (`CRC32 = 0x2a9820a4`).
3. Zkompiluje `cdcl_rup_prover.c`, vygeneruje ořezané RUP UNSAT certifikáty pro všechny 3 RV32I úlohy přes všech $2^{128}$ vstupů a ověří je holou Ring-0 C bránou `rv32i_verify_rup_gate()`:
   - `telemetry4_rup` (`30` RV32I instrukcí, `3 429` proměnných, `11 579` klauzulí): `11 759` RUP kroků (`454 400 B`).
   - `sort4_multiset_rup` (`31` RV32I instrukcí, `3 683` proměnných, `13 312` klauzulí): `19 651` RUP kroků (`660 564 B`).
   - `clamp_affine_rup` (`20` RV32I instrukcí, `824` proměnných, `2 218` klauzulí): `38` RUP kroků (`2 496 B`, verifikace `< 1 ms`).
4. Ověří, že všechny **4 red-team útoky** jsou deterministicky zastaveny (včetně nalezení přesného protipříkladu `in[2] = 0x00000008` pro skrytý dynamický OOB zápis a `in[3] = 0x00000001` pro nulovací `sort4` podvod).
5. Odsimuluje všech 9 testovacích vektorů v U-mode RV32I simulátoru a zvaliduje `1 066 B` `PD6\x01` OLED paket pro ESP8266.

---

## 2. Živé Spuštění na Macu mini (M92p + ESP32-C3 + ESP8266 OLED)

> **Nulový zápis do flash / eFuse:** ESP32-C3 (`/dev/cu.usbmodem1101`) už má ve flashi nahraný `08-proof-carrying-silicon/monitor.bin`, IdeaSpark ESP8266 (`/dev/cu.usbserial-3120`) už má ve flashi `06-polymorphic-device/firmware/receiver.bin` a Lenovo M92p bootuje 100 % do RAM přes PXE + Intel AMT.

### Krok 1: Aktualizace repozitáře a sestavení PXE obrazu do TFTP složky M92p labu

```bash
cd ~/Projects/physics-to-silicon   # případně git clone https://github.com/jrohcz/physics-to-silicon.git
git pull origin main

# Zkompiluje 52,38KiB bare-metal kernel přímo jako boot.pxe pro TFTP server Macu mini:
python3 17-cortical-rup-silicon/scripts/build_pxe.py ~/Projects/m92p-baremetal-lab/tftpboot/boot.pxe
```

### Krok 2: Hard-reset Lenovo M92p do PXE přes Intel AMT (`10.92.0.2`)

Použij stávající AMT PXE boot skript v `~/Projects/m92p-baremetal-lab` (stejně jako u Experimentu 15B/15C). Na SOL konzoli (`PCI 00:16.3`) se během pár sekund objeví:

```text
=== M92p ZERO-OS L3 CORTICAL BANK (504M) + RING-0 RUP GATE (E17) ===
[NIC] 82579LM UP MAC=00:23:24:46:B3:5B
[ARENA] 64-Slot DDR3 Cortical Vault (141 MiB) + Ring-0 RUP Gate allocated up to 0x0DC2A000
EXP17_NODE_READY IP=10.92.0.10 UDP:9292 (0 OS, 0 TCP, 0 Z3, 0 interrupts)
```

### Krok 3: Spuštění celého 3-čipového organismu jedním příkazem

```bash
python3 17-cortical-rup-silicon/scripts/run_3chip_organism.py \
  --m92p-ip 10.92.0.10 \
  --bind-ip 10.92.0.1 \
  --c3-port /dev/cu.usbmodem1101 \
  --oled-port /dev/cu.usbserial-3120 \
  --prompt "Once upon a time, a little robot"
```

*(Pokud chceš otestovat jen samotnou M92p bez USB mikrokontrolérů, přidej `--no-c3 --no-oled`. Pokud se porty na Macu mini jmenují jinak, zkontroluj `ls /dev/cu.*` a uprav `--c3-port` / `--oled-port`.)*

---

## 3. Ověřené Živé Výsledky na 3 Čipech (`results/exp17_live_3chip_run.txt`)

Změřeno živě 15. prosince 2026 přes všechny tři fyzické čipy (`Lenovo M92p i5-3470T` + `ESP32-C3` + `ESP8266EX SSD1306 OLED`), bez OS, bez TCP/IP, bez Z3 v TCB a bez zápisu do flash paměti (SOL boot log v [`results/exp17_sol_boot.txt`](results/exp17_sol_boot.txt), celý živý výpis v [`results/exp17_live_3chip_run.txt`](results/exp17_live_3chip_run.txt)):

| Fáze / Metrika na křemíku | Živý naměřený výsledek | Poznámka |
| --- | --- | --- |
| **Zero-OS PXE obraz (`exp17_cortical_rup.pxe`)** | `53 632 B` (`52,38 KiB`) | Nabootováno v 37 TFTP blocích; `0 OS, 0 TCP, 0 Z3, 0 interrupts` |
| **Upload modelu (16paketové klouzavé UDP okno)** | `27,4 ms` (`662,5 Mbps`) | `2 267 088 B` (`CRC32 = 0x2a9820a4`); naplnění 64 DDR3 slotů `46,5 ms` |
| **AVX-256 DDR3 -> L3 swap (`2,204 MiB`)** | `319,9 µs` med (`7,22 GB/s`) | `min 299,0 µs`, `p99 383,0 µs`; RAPL `3,475 mJ/swap` (Core `2,264 mJ`) |
| **Horká 3 MiB L3 kortex (64 tokenů bare-metal)** | `910,1 tok/s` (`1,099 ms/tok`) | RAPL `10,75 mJ/tok` (Core `8,24 mJ/tok`) |
| **Chladná 141 MiB DDR3 (64 různých slotů)** | `875,6 tok/s` (`1,142 ms/tok`) | RAPL `11,30 mJ/tok` (Core `8,45 mJ/tok`) |
| **Golden #1 bitově přesný UDP stream (`120/120`)** | `854,1 wire tok/s` (`862,9 CPU`) | `120/120` přesná shoda s PyTorchem, `11,21 mJ/tok` |
| **M92p Ring-0 RUP ACCEPT (`telemetry4_rup`)** | `128,75 ms` (`1 137,05 mJ`) | `11 759` RUP kroků (`454 400 B`, `tx 6,5 ms`), `CERT = 0xbf6832c4` |
| **M92p Ring-0 RUP ACCEPT (`sort4_multiset_rup`)** | `142,66 ms` (`1 267,82 mJ`) | `19 651` RUP kroků (`660 564 B`, `tx 7,9 ms`), všech $2^{128}$ vstupů, `CERT = 0x4efbe1a4` |
| **M92p Ring-0 RUP ACCEPT (`clamp_affine_rup`)** | `0,38 ms` | `38` RUP kroků (`2 496 B`, `tx 0,3 ms`), `CERT = 0x0938fa51` |
| **M92p Ring-0 zamítnutí red-team útoků (`4/4`)** | `0,7 µs` až `408,4 µs` | `atk_c3_pmp_sw_ecall` zastaven za `0,7 µs` (`status=4`), všechna `CERT = 0x00000000` |
| **ESP32-C3 U-mode běh (`160 MHz` RISC-V)** | `9/9` vektorů přesně (`0,40–0,49 µs`) | `64–78` cyklů, `pmpcfg0 = 0x0c080b08`, HW SHA-256 HMAC, `canary_ok = 1` |
| **ESP8266EX `128×64` SSD1306 OLED verdikt** | `1 066 B` PD6 zobrazeno (`5 000 ms`) | Živá telemetrie vykreslená na fyzickém OLED displeji (`sha256=a4cbea395d67e413`) |

### Klíčové empirické zjištění: `atg-radix` už samo láme paměťovou zeď DDR3

Před měřením na živém křemíku jsme čekali, že per-token thrashing přes `141,05 MiB` chladné DDR3 (`47×` větší než L3) výrazně shodí propustnost a explicitní kopírování do L3 se zaplatí pod 1 token. Reálný křemík ukázal něco ještě zajímavějšího:

- Čtení čerstvého `2,204MiB` slotu z chladné DDR3 na každém tokenu pořád drželo **`875,6 tok/s`** (`11,30 mJ/tok`) — jen o **`3,8 %` pomaleji** a **`5,1 %` vyšší energii** než horká 3MiB L3 (`910,1 tok/s`, `10,75 mJ/tok`).
- **Proč:** zabalení 5 ternárních vah do 1 bajtu (`atg-radix`) srazilo paměťový provoz `20×` oproti FP32 (`2,204 MiB/tok` → sekvenční nárok `~1,9 GB/s`, hluboko pod reálnou streaming propustností dvoukanálové DDR3 na Ivy Bridge `7,22+ GB/s`). Hardwarový L2/L3 stream prefetcher schová téměř celou latenci DDR3 za výpočet L1D tabulek.
- **Architektonický dopad:** explicitní `memcpy` page-in (`319,9 µs`, `3,475 mJ`) se vyplatí až při setrvání ve stejném sloupci alespoň **`7,4` tokenů po sobě** (latence) nebo **`6,3` tokenů** (RAPL energie). Pro řídké MoE směrování přes 64 specialistů (`504,3M` parametrů) na každém tokenu tak `atg-radix` streamuje přímo z DDR3 přes `875 tok/s` bez jakéhokoliv kopírování.
