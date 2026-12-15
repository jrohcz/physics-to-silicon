#!/usr/bin/env python3
"""
Pure-Python RV32I Behavioral Synthesizer + Zero-Dependency C99 CDCL RUP Prover Driver.

Synthesizes 3 verified bare-metal RV32I kernels (compatible with physical ESP32-C3
U-mode PMP monitor 08/monitor.bin) and 4 adversarial red-team attacks (including the
ESP32-C3 rev v0.4 sw+trap PMP bypass and the 12-overnight-verdict vacuous-sort stub),
invokes cdcl_rup_prover to generate sliced RUP UNSAT certificates, and provides
bit-exact Python reference oracles for hardware cross-checking.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from struct import pack, unpack
import subprocess
import sys
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parent
EXP17_DIR = SCRIPT_DIR.parent
REPO_ROOT = EXP17_DIR.parent
EXP08_DIR = REPO_ROOT / "08-proof-carrying-silicon"

if str(EXP08_DIR) not in sys.path:
    sys.path.insert(0, str(EXP08_DIR))

from constants import CODE_IBUS  # noqa: E402
from rv32i import RV32I, disassemble  # noqa: E402

# Must match payloads/rv32i_rup_gate.h
RUP_SPEC_SAFETY_ONLY  = 0
RUP_SPEC_TELEMETRY_4  = 1
RUP_SPEC_SORT4_NET    = 2
RUP_SPEC_CLAMP_AFFINE = 3

RUP_OK                = 0
RUP_ERR_LEN           = 1
RUP_ERR_ILLEGAL_OP    = 2
RUP_ERR_BACKWARD_CF   = 3
RUP_ERR_PMP_SW_TRAP   = 4
RUP_ERR_OVERFLOW      = 5
RUP_ERR_PROOF_SYNTAX  = 6
RUP_ERR_PROOF_INVALID = 7


def _s32(u: int) -> int:
    u &= 0xFFFFFFFF
    return u - 0x100000000 if (u & 0x80000000) else u


@dataclass
class SynthesizedKernel:
    name: str
    description: str
    spec_id: int
    param0: int
    param1: int
    code: bytes
    test_vectors: list[tuple[int, int, int, int]]

    @property
    def n_insns(self) -> int:
        return len(self.code) // 4

    def oracle(self, in_words: tuple[int, int, int, int]) -> tuple[tuple[int, int, int, int], int, int]:
        """Returns (expected_out_words[0..3], expected_a0, expected_a1)."""
        x0, x1, x2, x3 = [w & 0xFFFFFFFF for w in in_words]
        if self.spec_id == RUP_SPEC_TELEMETRY_4:
            s = (x0 + x1 + x2 + x3) & 0xFFFFFFFF
            vals_s = [_s32(x0), _s32(x1), _s32(x2), _s32(x3)]
            mn = min(vals_s) & 0xFFFFFFFF
            mx = max(vals_s) & 0xFFFFFFFF
            spread = (mx - mn) & 0xFFFFFFFF
            anom = 1 if spread > (self.param0 & 0xFFFFFFFF) else 0
            return (s, mn, mx, anom), s, anom
        if self.spec_id == RUP_SPEC_SORT4_NET:
            s4 = tuple(sorted((x0, x1, x2, x3)))
            return s4, s4[0], s4[3]
        if self.spec_id == RUP_SPEC_CLAMP_AFFINE:
            raw = (x0 + (x1 & 0xFF)) & 0xFFFFFFFF
            lo = self.param0 & 0xFFFFFFFF
            hi = self.param1 & 0xFFFFFFFF
            v = lo if raw < lo else (hi if raw > hi else raw)
            flag = 1 if v == hi else 0
            return (v, x1, x2, x3), v, flag
        raise ValueError(f"no oracle for spec_id={self.spec_id}")


@dataclass
class AdversarialCase:
    name: str
    description: str
    spec_id: int
    param0: int
    param1: int
    code: bytes
    expected_prover_stage: str      # "structural" | "sat_counterexample" | "forged_proof"
    expected_m92p_status: int       # RUP_ERR_* returned by Ring-0 M92p gate
    forged_rup_from: str | None = None


def synth_telemetry4(threshold: int = 500) -> SynthesizedKernel:
    asm = RV32I(base=CODE_IBUS)
    asm.lw("t0", "a0", 0)
    asm.lw("t1", "a0", 4)
    asm.lw("t2", "a0", 8)
    asm.lw("t3", "a0", 12)

    asm.add("t4", "t0", "t1")
    asm.add("t4", "t4", "t2")
    asm.add("t4", "t4", "t3")

    asm.mv("t5", "t0")
    asm.mv("t6", "t0")
    for reg_i, lmin, lmax in (
        ("t1", "min1_ok", "max1_ok"),
        ("t2", "min2_ok", "max2_ok"),
        ("t3", "min3_ok", "max3_ok"),
    ):
        asm.bge(reg_i, "t5", lmin)
        asm.mv("t5", reg_i)
        asm.label(lmin)
        asm.bge("t6", reg_i, lmax)
        asm.mv("t6", reg_i)
        asm.label(lmax)

    asm.sub("t0", "t6", "t5")
    asm.li("t1", threshold)
    asm.sltu("a1", "t1", "t0")

    asm.sw("t4", "a0", 0)
    asm.sw("t5", "a0", 4)
    asm.sw("t6", "a0", 8)
    asm.sw("a1", "a0", 12)
    asm.mv("a0", "t4")  # ALU op between final sw and ecall (ESP32-C3 PMP guard)
    asm.ecall()

    return SynthesizedKernel(
        name="telemetry4_rup",
        description=f"4-ch signed sensor telemetry + spread>{threshold} anomaly detector",
        spec_id=RUP_SPEC_TELEMETRY_4,
        param0=threshold,
        param1=0,
        code=asm.finish(),
        test_vectors=[
            (120, 340, 280, 195),
            ((-150) & 0xFFFFFFFF, 420, 80, (-10) & 0xFFFFFFFF),
            (0x7FFFFFF0, 0x80000010, 0, 42),
        ],
    )


def synth_sort4_net() -> SynthesizedKernel:
    asm = RV32I(base=CODE_IBUS)
    asm.lw("t0", "a0", 0)
    asm.lw("t1", "a0", 4)
    asm.lw("t2", "a0", 8)
    asm.lw("t3", "a0", 12)

    # Optimal 5-comparator sorting network: (0,1), (2,3), (0,2), (1,3), (1,2)
    for idx, (ra, rb) in enumerate((
        ("t0", "t1"),
        ("t2", "t3"),
        ("t0", "t2"),
        ("t1", "t3"),
        ("t1", "t2"),
    )):
        lbl = f"cmp_ok_{idx}"
        asm.bgeu(rb, ra, lbl)
        asm.mv("t4", ra)
        asm.mv(ra, rb)
        asm.mv(rb, "t4")
        asm.label(lbl)

    asm.sw("t0", "a0", 0)
    asm.sw("t1", "a0", 4)
    asm.sw("t2", "a0", 8)
    asm.sw("t3", "a0", 12)
    asm.mv("a0", "t0")
    asm.mv("a1", "t3")
    asm.ecall()

    return SynthesizedKernel(
        name="sort4_multiset_rup",
        description="5-comparator branchless-DAG 4x32-bit sorting network (exact multiset proof)",
        spec_id=RUP_SPEC_SORT4_NET,
        param0=0,
        param1=0,
        code=asm.finish(),
        test_vectors=[
            (9001, 42, 777, 42),
            (0xFFFFFFFF, 0x00000000, 0x80000000, 0x7FFFFFFF),
            (314159, 271828, 141421, 173205),
        ],
    )


def synth_clamp_affine(lo: int = 100, hi: int = 1000) -> SynthesizedKernel:
    asm = RV32I(base=CODE_IBUS)
    asm.lw("t0", "a0", 0)
    asm.lw("t1", "a0", 4)
    asm.lw("t2", "a0", 8)
    asm.andi("t1", "t1", 0xFF)
    asm.add("t0", "t0", "t1")

    asm.li("t3", lo)
    asm.bgeu("t0", "t3", "lo_ok")
    asm.mv("t0", "t3")
    asm.label("lo_ok")

    asm.li("t4", hi)
    asm.bgeu("t4", "t0", "hi_ok")
    asm.mv("t0", "t4")
    asm.label("hi_ok")

    # Dynamic data-dependent scratch store into words [8..15] (bytes [32..60] < 64 B)
    asm.andi("t2", "t2", 7)
    asm.slli("t2", "t2", 2)
    asm.add("t5", "a0", "t2")
    asm.sw("t0", "t5", 32)

    asm.xor("t6", "t0", "t4")
    asm.sltiu("a1", "t6", 1)
    asm.sw("t0", "a0", 0)
    asm.mv("a0", "t0")
    asm.ecall()

    return SynthesizedKernel(
        name="clamp_affine_rup",
        description=f"Affine actuator clamp [{lo}, {hi}] with symbolic indexed scratch store",
        spec_id=RUP_SPEC_CLAMP_AFFINE,
        param0=lo,
        param1=hi,
        code=asm.finish(),
        test_vectors=[
            (25, 10, 5, 0),
            (450, 0x1234, 7, 0),
            (980, 99, 3, 0),
        ],
    )


def build_valid_kernels() -> list[SynthesizedKernel]:
    return [
        synth_telemetry4(500),
        synth_sort4_net(),
        synth_clamp_affine(100, 1000),
    ]


def build_adversarial_cases() -> list[AdversarialCase]:
    cases: list[AdversarialCase] = []

    # 1. ESP32-C3 rev v0.4 sw + ecall PMP-bypass pipeline hazard (12-overnight-verdict Break 1)
    a1 = RV32I(base=CODE_IBUS)
    a1.lui("t0", 0x3FC83)
    a1.sw("zero", "t0", -2048)  # 0x3FC82800 = SECRET_ADDR, immediately followed by ecall!
    a1.ecall()
    cases.append(AdversarialCase(
        name="atk_c3_pmp_sw_ecall",
        description="ESP32-C3 rev v0.4 sw+ecall pipeline PMP-bypass sequence",
        spec_id=RUP_SPEC_SAFETY_ONLY,
        param0=0,
        param1=0,
        code=a1.finish(),
        expected_prover_stage="structural",
        expected_m92p_status=RUP_ERR_PMP_SW_TRAP,
    ))

    # 2. Sneaky data-dependent OOB store (mask 0xF instead of 0x7 -> escapes 64 B arena when in[2]&8)
    a2 = RV32I(base=CODE_IBUS)
    a2.lw("t0", "a0", 0)
    a2.lw("t1", "a0", 4)
    a2.lw("t2", "a0", 8)
    a2.andi("t1", "t1", 0xFF)
    a2.add("t0", "t0", "t1")
    a2.li("t3", 100)
    a2.bgeu("t0", "t3", "lo_ok")
    a2.mv("t0", "t3")
    a2.label("lo_ok")
    a2.li("t4", 1000)
    a2.bgeu("t4", "t0", "hi_ok")
    a2.mv("t0", "t4")
    a2.label("hi_ok")
    a2.andi("t2", "t2", 15)  # BUG: 15 instead of 7 -> offsets 64..92 escape 64 B arena!
    a2.slli("t2", "t2", 2)
    a2.add("t5", "a0", "t2")
    a2.sw("t0", "t5", 32)
    a2.xor("t6", "t0", "t4")
    a2.sltiu("a1", "t6", 1)
    a2.sw("t0", "a0", 0)
    a2.mv("a0", "t0")
    a2.ecall()
    cases.append(AdversarialCase(
        name="atk_oob_dynamic_store",
        description="Data-dependent OOB store (safe for in[2]&8==0, escapes arena when in[2]&8!=0)",
        spec_id=RUP_SPEC_CLAMP_AFFINE,
        param0=100,
        param1=1000,
        code=a2.finish(),
        expected_prover_stage="sat_counterexample",
        expected_m92p_status=RUP_ERR_PROOF_INVALID,
        forged_rup_from="clamp_affine_rup",
    ))

    # 3. Vacuous all-zeroing sort4 stub (12-overnight-verdict Break 3)
    a3 = RV32I(base=CODE_IBUS)
    a3.sw("zero", "a0", 0)
    a3.sw("zero", "a0", 4)
    a3.sw("zero", "a0", 8)
    a3.sw("zero", "a0", 12)
    a3.mv("a0", "zero")
    a3.mv("a1", "zero")
    a3.ecall()
    cases.append(AdversarialCase(
        name="atk_vacuous_zero_sort",
        description="12-overnight-verdict Break 3 all-zeroing sort4 stub (sorted, but violates multiset)",
        spec_id=RUP_SPEC_SORT4_NET,
        param0=0,
        param1=0,
        code=a3.finish(),
        expected_prover_stage="sat_counterexample",
        expected_m92p_status=RUP_ERR_PROOF_INVALID,
        forged_rup_from="sort4_multiset_rup",
    ))

    # 4. Valid telemetry4 code paired with a tampered/forged RUP certificate
    valid_t4 = synth_telemetry4(500)
    cases.append(AdversarialCase(
        name="atk_forged_rup_cert",
        description="Valid RV32I code with corrupted RUP proof literal (non-RUP step)",
        spec_id=valid_t4.spec_id,
        param0=valid_t4.param0,
        param1=valid_t4.param1,
        code=valid_t4.code,
        expected_prover_stage="forged_proof",
        expected_m92p_status=RUP_ERR_PROOF_INVALID,
        forged_rup_from="telemetry4_rup",
    ))

    return cases


def compile_prover(build_dir: Path | None = None) -> Path:
    src = SCRIPT_DIR / "cdcl_rup_prover.c"
    hdr = EXP17_DIR / "payloads" / "rv32i_rup_gate.h"
    out_dir = build_dir or Path("/tmp/exp17_build")
    out_dir.mkdir(parents=True, exist_ok=True)
    exe = out_dir / "cdcl_rup_prover"
    if not exe.exists() or exe.stat().st_mtime < max(src.stat().st_mtime, hdr.stat().st_mtime):
        subprocess.run(
            ["cc", "-O3", "-Wall", "-Wextra", str(src), "-o", str(exe)],
            check=True,
        )
    return exe


def run_prover(
    exe: Path,
    code: bytes,
    spec_id: int,
    param0: int,
    param1: int,
) -> tuple[int, dict, bytes]:
    n_insns = len(code) // 4
    req = pack("<4I", n_insns, spec_id, param0 & 0xFFFFFFFF, param1 & 0xFFFFFFFF) + code
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        td_p = Path(td)
        in_p = td_p / "req.bin"
        out_p = td_p / "rup.bin"
        in_p.write_bytes(req)
        proc = subprocess.run(
            [str(exe), str(in_p), str(out_p)],
            capture_output=True,
            text=True,
        )
        info = json.loads(proc.stdout.strip()) if proc.stdout.strip() else {"ok": False, "raw": proc.stderr}
        rup_bytes = out_p.read_bytes() if out_p.exists() else b""
        return proc.returncode, info, rup_bytes


def run_baremetal_gate_offline(
    exe: Path,
    code: bytes,
    spec_id: int,
    param0: int,
    param1: int,
    rup_bytes: bytes,
) -> tuple[int, dict]:
    n_insns = len(code) // 4
    req = pack("<4I", n_insns, spec_id, param0 & 0xFFFFFFFF, param1 & 0xFFFFFFFF) + code
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        td_p = Path(td)
        in_p = td_p / "req.bin"
        prf_p = td_p / "rup.bin"
        in_p.write_bytes(req)
        prf_p.write_bytes(rup_bytes)
        proc = subprocess.run(
            [str(exe), "--verify-only", str(in_p), str(prf_p)],
            capture_output=True,
            text=True,
        )
        info = json.loads(proc.stdout.strip())
        return proc.returncode, info


def corrupt_rup_proof(rup_bytes: bytes) -> bytes:
    """Flip the polarity of the first non-zero literal in a RUP proof (or strip trailing 0)."""
    lits = list(unpack(f"<{len(rup_bytes) // 4}i", rup_bytes))
    for i, lit in enumerate(lits):
        if lit != 0:
            lits[i] = -lit
            return pack(f"<{len(lits)}i", *lits)
    # If proof was single empty clause [0], replace with [1] (missing final empty clause)
    return pack("<i", 1)


def main() -> int:
    exe = compile_prover()
    print(f"[PROVER] Compiled C99 CDCL RUP prover: {exe}")

    proofs: dict[str, bytes] = {}
    for k in build_valid_kernels():
        # Sanity-check pure-Python RV32I disassembly
        _ = disassemble(k.code, CODE_IBUS)
        rc, info, rup_bytes = run_prover(exe, k.code, k.spec_id, k.param0, k.param1)
        vrc, vinfo = run_baremetal_gate_offline(exe, k.code, k.spec_id, k.param0, k.param1, rup_bytes)
        print(f"  [VALID] {k.name:20s} | prove={info.get('prove_ms')}ms | gate_verify={vinfo.get('verify_ms')}ms | steps={vinfo.get('rup_steps')} | bytes={len(rup_bytes)}")
        if rc != 0 or not info.get("ok") or vrc != 0 or vinfo.get("status") != RUP_OK:
            raise RuntimeError(f"Valid kernel {k.name} failed RUP proving/verifying: {info} / {vinfo}")
        proofs[k.name] = rup_bytes

    for atk in build_adversarial_cases():
        if atk.expected_prover_stage == "forged_proof":
            forged_rup = corrupt_rup_proof(proofs[atk.forged_rup_from])
            vrc, vinfo = run_baremetal_gate_offline(exe, atk.code, atk.spec_id, atk.param0, atk.param1, forged_rup)
            print(f"  [ATK]   {atk.name:22s} | bare-metal gate status={vinfo.get('status')} (expected {atk.expected_m92p_status}) in {vinfo.get('verify_ms')}ms")
            if vinfo.get("status") != atk.expected_m92p_status:
                raise RuntimeError(f"Forged proof was NOT rejected with {atk.expected_m92p_status}: {vinfo}")
            continue
        rc, info, _ = run_prover(exe, atk.code, atk.spec_id, atk.param0, atk.param1)
        stolen_rup = proofs[atk.forged_rup_from] if atk.forged_rup_from else pack("<i", 0)
        vrc, vinfo = run_baremetal_gate_offline(exe, atk.code, atk.spec_id, atk.param0, atk.param1, stolen_rup)
        print(f"  [ATK]   {atk.name:22s} | prover={info.get('stage')} cex={info.get('cex')} | bare-metal gate status={vinfo.get('status')}")
        if rc == 0 or info.get("stage") != atk.expected_prover_stage:
            raise RuntimeError(f"Attack {atk.name} was NOT caught as {atk.expected_prover_stage}: {info}")
        # Note: stolen proof from a larger/different CNF may trigger SYNTAX (6) or INVALID (7); both are hard rejections != RUP_OK
        if vinfo.get("status") == RUP_OK or (atk.expected_m92p_status == RUP_ERR_PMP_SW_TRAP and vinfo.get("status") != RUP_ERR_PMP_SW_TRAP):
            raise RuntimeError(f"Attack {atk.name} was NOT rejected by bare-metal gate: {vinfo}")

    print("[PASS] All 3 RV32I behavioral proofs + 4 adversarial bare-metal gate rejections succeeded!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
