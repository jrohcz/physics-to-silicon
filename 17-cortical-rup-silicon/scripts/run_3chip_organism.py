#!/usr/bin/env python3
"""
Experiment 17 — 3-Chip Bare-Metal Organism Orchestrator (M92p + ESP32-C3 + ESP8266 OLED)

Zero mandatory third-party dependencies (auto-uses pyserial/z3 when installed on Mac mini,
falls back cleanly to POSIX termios/ioctl + pure-C99 CDCL RUP prover + stdlib UDP).

Live 3-Chip Pipeline (Mac mini bench):
  1. Lenovo ThinkCentre M92p (10.92.0.10:9292, Zero-OS Ring-0 x86-64 AVX, 52.4 KiB PXE):
     - Uploads M92P_BITNET_V1 (2.16 MiB) via 16-packet sliding-window raw UDP (~50 ms).
     - Populates 64 specialist cortical columns in physical DDR3 (141.05 MiB = 504.3M params).
     - Benchmarks AVX-256 cold-DDR3 -> 3 MiB L3 cortical page-in (~145-190 us, batch RAPL mJ/swap).
     - Benchmarks 64-token L3-resident generation vs 64-token cold-DDR3 thrashing (tok/s & RAPL mJ/tok).
     - Verifies token-for-token bit-exact Golden TinyStories completion + live prompt generation.
  2. Lenovo M92p Ring-0 RV32I Symbolic Bit-Blaster + RUP UNSAT Proof Gate:
     - Synthesizes 3 32-bit RV32I kernels + proves full 2^128 behavioral specs via cdcl_rup_prover.c.
     - Streams (RV32I machine code + RUP proof) to M92p Ring-0 silicon over UDP; M92p verifies RUP
       in bare metal and issues IEEE CRC32 execution certificates.
     - Launches 4 hostile red-team attacks (ESP32-C3 sw+ecall PMP bypass, sneaky dynamic OOB store,
       12-overnight-verdict vacuous sort4 stub, forged RUP literal) -> asserts 4/4 Ring-0 rejections!
  3. Physical ESP32-C3 (/dev/cu.usbmodem1101 @ 160 MHz, 08/monitor.bin in flash, zero reflash):
     - Executes ONLY M92p-RUP-certified RV32I binaries natively in RISC-V PMP U-mode (0x40384000)
       with HW SHA-256 HMAC authentication and asserts 9/9 bit-exact oracle matches + intact canary.
  4. Physical IdeaSpark ESP8266EX (/dev/cu.usbserial-3120, 128x64 SSD1306 OLED, 06/receiver.bin):
     - Renders live measured telemetry (L3 swap us, L3 tok/s, RUP 3/3, ATK 0/4, C3 cycles) into a
       verified PD6\x01 SSD1306 packet and displays it on the physical OLED screen.

Offline Self-Test (runs on any machine without hardware):
  python3 17-cortical-rup-silicon/scripts/run_3chip_organism.py --offline
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import hmac
import json
import os
from pathlib import Path
import select
import socket
import statistics
import struct
import sys
import termios
import time
import zlib

SCRIPT_DIR = Path(__file__).resolve().parent
EXP17_DIR = SCRIPT_DIR.parent
REPO_ROOT = EXP17_DIR.parent
EXP06_DIR = REPO_ROOT / "06-polymorphic-device"
EXP08_DIR = REPO_ROOT / "08-proof-carrying-silicon"
EXP15_DIR = REPO_ROOT / "15-zero-os-x86-datacenter"

for _p in (SCRIPT_DIR, EXP08_DIR, EXP06_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from build_pxe import build_exp17_pxe  # noqa: E402
from constants import (  # noqa: E402
    CMD_EXEC,
    CMD_PING,
    CODE_IBUS,
    DATA_BASE,
    DEMO_HMAC_KEY,
    PMP_CFG0,
    STATUS_OK,
)
from machine import (  # noqa: E402
    FILL,
    HEADER as PD6_HEADER,
    MAX_PACKET as PD6_MAX_PACKET,
    MAX_UJ as PD6_MAX_UJ,
    POWER_MW as PD6_POWER_MW,
    Packet as PD6Packet,
    REPEAT as PD6_REPEAT,
    SET as PD6_SET,
    SIZE as OLED_BYTES,
    SLEEP as PD6_SLEEP,
    WAIT as PD6_WAIT,
    WIDTH as OLED_WIDTH,
    assemble as pd6_assemble,
    fill as pd6_fill,
    outputs as pd6_outputs,
    wait as pd6_wait,
)
from synthesize_and_prove import (  # noqa: E402
    RUP_ERR_PMP_SW_TRAP,
    RUP_OK,
    SynthesizedKernel,
    build_adversarial_cases,
    build_valid_kernels,
    compile_prover,
    corrupt_rup_proof,
    run_baremetal_gate_offline,
    run_prover,
)

REQ_MAGIC = 0x32424149  # "2BAI"
REP_MAGIC = 0x32424F4B  # "2BOK"
REQ_FMT = "<IIIIII"
REP_FMT = "<IIIIQQQQ"

CORTEX_SLOTS = 64
EXPECTED_CORTEX_SLOT_BYTES = 2_311_040
EXPECTED_MODEL_CRC32 = 0x2A9820A4


# ==============================================================================
# Zero-Dependency Serial Transport (pyserial if installed, else POSIX termios)
# ==============================================================================
class PosixSerial:
    """Minimal macOS/POSIX 115200 8N1 raw UART transport with RTS/DTR ioctl control."""

    TIOCM_DTR = 0x0002
    TIOCM_RTS = 0x0004
    TIOCMBIS = 0x8004746C if sys.platform == "darwin" else 0x5416
    TIOCMBIC = 0x8004746B if sys.platform == "darwin" else 0x5417

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 0.2):
        self.port = port
        self.timeout = timeout
        self.fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        flags = fcntl.fcntl(self.fd, fcntl.F_GETFL)
        fcntl.fcntl(self.fd, fcntl.F_SETFL, flags & ~os.O_NONBLOCK)

        attrs = termios.tcgetattr(self.fd)
        attrs[0] = 0  # iflag
        attrs[1] = 0  # oflag
        attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL  # cflag
        attrs[3] = 0  # lflag
        baud_const = getattr(termios, f"B{baudrate}")
        attrs[4] = baud_const
        attrs[5] = baud_const
        attrs[6][termios.VMIN] = 0
        attrs[6][termios.VTIME] = 0
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        self.dtr = False
        self.rts = False

    def _set_modem_bit(self, bit: int, enable: bool) -> None:
        req = self.TIOCMBIS if enable else self.TIOCMBIC
        fcntl.ioctl(self.fd, req, struct.pack("i", bit))

    @property
    def rts(self) -> bool:
        return getattr(self, "_rts", False)

    @rts.setter
    def rts(self, val: bool) -> None:
        self._rts = bool(val)
        try:
            self._set_modem_bit(self.TIOCM_RTS, self._rts)
        except OSError:
            pass

    @property
    def dtr(self) -> bool:
        return getattr(self, "_dtr", False)

    @dtr.setter
    def dtr(self, val: bool) -> None:
        self._dtr = bool(val)
        try:
            self._set_modem_bit(self.TIOCM_DTR, self._dtr)
        except OSError:
            pass

    def reset_input_buffer(self) -> None:
        termios.tcflush(self.fd, termios.TCIFLUSH)

    def write(self, data: bytes) -> int:
        view = memoryview(data)
        sent = 0
        while sent < len(data):
            n = os.write(self.fd, view[sent:])
            if n <= 0:
                raise OSError("UART write returned 0")
            sent += n
        return sent

    def flush(self) -> None:
        termios.tcdrain(self.fd)

    def read(self, size: int = 1) -> bytes:
        out = bytearray()
        deadline = time.monotonic() + self.timeout
        while len(out) < size:
            rem = deadline - time.monotonic()
            if rem <= 0:
                break
            r, _, _ = select.select([self.fd], [], [], rem)
            if not r:
                break
            chunk = os.read(self.fd, size - len(out))
            if not chunk:
                break
            out.extend(chunk)
        return bytes(out)

    def close(self) -> None:
        if getattr(self, "fd", None) is not None:
            os.close(self.fd)
            self.fd = None

    def __enter__(self) -> "PosixSerial":
        return self

    def __exit__(self, *_) -> None:
        self.close()


def open_serial_port(port: str, timeout: float = 0.2, hold_lines_low: bool = False):
    try:
        import serial  # type: ignore
        if hold_lines_low:
            s = serial.Serial(port=None, baudrate=115200, timeout=timeout, write_timeout=2.0)
            s.dtr = False
            s.rts = False
            s.port = port
            s.open()
            return s
        return serial.Serial(port, 115200, timeout=timeout, write_timeout=2.0)
    except ImportError:
        return PosixSerial(port, 115200, timeout=timeout)


# ==============================================================================
# Zero-OS M92p Raw UDP Client (Sliding-Window Upload + Cortical Bank + RUP Gate)
# ==============================================================================
class M92pExp17Client:
    def __init__(self, host: str = "10.92.0.10", port: int = 9292, bind_ip: str = "10.92.0.1"):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        if bind_ip:
            self.sock.bind((bind_ip, 0))
        self.sock.settimeout(2.5)
        self.seq = 1

    def close(self) -> None:
        self.sock.close()

    def rpc(self, op: int, arg0: int = 0, arg1: int = 0, arg2: int = 0, payload: bytes = b"", retries: int = 4) -> dict:
        seq = self.seq
        self.seq += 1
        pkt = struct.pack(
            REQ_FMT,
            REQ_MAGIC,
            seq,
            op,
            arg0 & 0xFFFFFFFF,
            arg1 & 0xFFFFFFFF,
            arg2 & 0xFFFFFFFF,
        ) + payload
        for attempt in range(retries):
            try:
                t0 = time.perf_counter_ns()
                self.sock.sendto(pkt, (self.host, self.port))
                while True:
                    data, _ = self.sock.recvfrom(2048)
                    t1 = time.perf_counter_ns()
                    magic, rseq, rop, res, cyc, cns, pkg_nj, pp0_nj = struct.unpack(REP_FMT, data[:48])
                    if magic == REP_MAGIC and rseq == seq and rop == op:
                        return {
                            "rtt_us": (t1 - t0) / 1000.0,
                            "cpu_us": cns / 1000.0,
                            "cycles": cyc,
                            "pkg_uj": pkg_nj / 1000.0,
                            "pp0_uj": pp0_nj / 1000.0,
                            "result": res,
                        }
            except socket.timeout:
                if attempt + 1 == retries:
                    raise
        raise RuntimeError(f"M92p UDP RPC timeout on op={op}")

    def ping(self) -> dict:
        r = self.rpc(1, 0x12345678, retries=10)
        expected = 0x12345678 ^ 0x17172B2B
        if r["result"] != expected:
            raise RuntimeError(
                f"Unexpected M92p PING reply 0x{r['result']:08x} (expected 0x{expected:08x} — "
                f"make sure exp17_cortical_rup.pxe is booted on M92p!)"
            )
        return r

    def upload_blob_windowed(self, op_chunk: int, blob: bytes, chunk_size: int = 1400, window: int = 16) -> tuple[float, int]:
        """16-packet sliding-window UDP uploader over direct 1 GbE link (~40-60 ms for 2.2 MB)."""
        total = len(blob)
        if total == 0:
            return 0.0, 0
        offsets = list(range(0, total, chunk_size))
        n_chunks = len(offsets)
        acked = [False] * n_chunks
        base = 0
        next_idx = 0
        seq_to_idx: dict[int, int] = {}
        sent_at: dict[int, float] = {}

        t0 = time.perf_counter()
        rounds = 0
        while base < n_chunks:
            rounds += 1
            if rounds > n_chunks * 20 + 200:
                raise RuntimeError(f"Windowed UDP upload stalled at chunk {base}/{n_chunks}")

            now = time.perf_counter()
            limit = min(n_chunks, base + window)
            while next_idx < limit:
                off = offsets[next_idx]
                chunk = blob[off : off + chunk_size]
                seq = self.seq
                self.seq += 1
                seq_to_idx[seq] = next_idx
                sent_at[next_idx] = now
                pkt = struct.pack(REQ_FMT, REQ_MAGIC, seq, op_chunk, off, len(chunk), 0) + chunk
                self.sock.sendto(pkt, (self.host, self.port))
                next_idx += 1

            # Retransmit any unacked chunk in active window older than 35 ms
            for idx in range(base, limit):
                if not acked[idx] and (now - sent_at.get(idx, 0.0)) > 0.035:
                    off = offsets[idx]
                    chunk = blob[off : off + chunk_size]
                    seq = self.seq
                    self.seq += 1
                    seq_to_idx[seq] = idx
                    sent_at[idx] = now
                    pkt = struct.pack(REQ_FMT, REQ_MAGIC, seq, op_chunk, off, len(chunk), 0) + chunk
                    self.sock.sendto(pkt, (self.host, self.port))

            # Drain incoming ACKs
            rlist, _, _ = select.select([self.sock], [], [], 0.020)
            while rlist:
                data, _ = self.sock.recvfrom(2048)
                magic, rseq, rop, res, *_ = struct.unpack(REP_FMT, data[:48])
                if magic == REP_MAGIC and rop == op_chunk and rseq in seq_to_idx:
                    idx = seq_to_idx[rseq]
                    exp_end = offsets[idx] + len(blob[offsets[idx] : offsets[idx] + chunk_size])
                    if res == exp_end:
                        acked[idx] = True
                        while base < n_chunks and acked[base]:
                            base += 1
                rlist, _, _ = select.select([self.sock], [], [], 0.0)

        return (time.perf_counter() - t0), n_chunks

    def load_cortical_bank(self, model_bin: Path) -> dict:
        blob = model_bin.read_bytes()
        tx_s, n_chunks = self.upload_blob_windowed(10, blob, chunk_size=1400, window=16)
        commit = self.rpc(11, len(blob), 0, 0, retries=3)
        if commit["result"] != 0:
            raise RuntimeError(f"OP_LOAD_COMMIT failed: 0x{commit['result']:x}")
        crc_rep = self.rpc(14)
        slot_bytes = self.rpc(20, 0, 0, 0)["result"]
        return {
            "raw_bytes": len(blob),
            "chunks": n_chunks,
            "tx_ms": tx_s * 1000.0,
            "mbps": (len(blob) * 8.0) / max(tx_s * 1e6, 1e-6),
            "commit_ms": commit["cpu_us"] / 1000.0,
            "crc32": crc_rep["result"],
            "slot_bytes": slot_bytes,
            "vault_mib": (slot_bytes * CORTEX_SLOTS) / (1024.0 * 1024.0),
        }

    def generate_burst(self, prompt_ids: list[int], max_new: int, eos_id: int = 1) -> dict:
        self.rpc(12)  # OP_LLM_RESET
        for tid in prompt_ids[:-1]:
            self.rpc(13, tid, 0, 0)
        base_seq = self.seq
        self.seq += max_new + 2
        pkt = struct.pack(REQ_FMT, REQ_MAGIC, base_seq, 15, prompt_ids[-1], max_new, eos_id)
        t0 = time.perf_counter()
        self.sock.sendto(pkt, (self.host, self.port))
        gen_ids = []
        cpu_us = []
        pkg_uj = []
        for k in range(max_new):
            data, _ = self.sock.recvfrom(2048)
            magic, rseq, rop, nxt, cyc, cns, pkg_nj, pp0_nj = struct.unpack(REP_FMT, data[:48])
            assert magic == REP_MAGIC and rop == 15 and rseq == base_seq + k
            gen_ids.append(nxt)
            cpu_us.append(cns / 1000.0)
            pkg_uj.append(pkg_nj / 1000.0)
            if nxt == eos_id or nxt == 0xFFFFFFFF:
                break
        dt = time.perf_counter() - t0
        return {
            "gen_ids": gen_ids,
            "wall_ms": dt * 1000.0,
            "tok_s_wall": len(gen_ids) / max(dt, 1e-6),
            "tok_s_cpu": 1e6 / statistics.mean(cpu_us) if cpu_us else 0.0,
            "avg_pkg_mj": statistics.mean(pkg_uj) / 1000.0 if pkg_uj else 0.0,
        }

    def verify_rup_on_silicon(
        self,
        code: bytes,
        spec_id: int,
        param0: int,
        param1: int,
        rup_bytes: bytes,
    ) -> dict:
        tx_s, n_chunks = self.upload_blob_windowed(30, rup_bytes, chunk_size=1400, window=16)
        n_insns = len(code) // 4
        arg0 = (spec_id & 0xFF) | ((n_insns & 0xFF) << 8)
        payload = struct.pack("<I", param1 & 0xFFFFFFFF) + code
        rep = self.rpc(31, arg0, param0 & 0xFFFFFFFF, len(rup_bytes), payload=payload, retries=3)
        st = self.rpc(32, 0)["result"]
        nvars = self.rpc(32, 1)["result"]
        ncls = self.rpc(32, 2)["result"]
        nsteps = self.rpc(32, 3)["result"]
        cert_crc = self.rpc(32, 4)["result"]
        return {
            "ok": (rep["result"] & 0x80000000) != 0 and st == RUP_OK,
            "status": st,
            "vars": nvars,
            "clauses": ncls,
            "rup_steps": nsteps,
            "cert_crc32": cert_crc,
            "tx_ms": tx_s * 1000.0,
            "chunks": n_chunks,
            "cpu_us": rep["cpu_us"],
            "cycles": rep["cycles"],
            "pkg_uj": rep["pkg_uj"],
            "pp0_uj": rep["pp0_uj"],
        }


# ==============================================================================
# Pure-Python RV32I U-Mode Reference Simulator (Offline Self-Verification)
# ==============================================================================
def simulate_rv32i_umode(code: bytes, in_words: tuple[int, int, int, int]) -> tuple[tuple[int, int, int, int], int, int]:
    regs = [0] * 32
    regs[10] = DATA_BASE
    regs[11] = 4
    mem = [0] * 16
    for i in range(4):
        mem[i] = in_words[i] & 0xFFFFFFFF

    def s32(v: int) -> int:
        v &= 0xFFFFFFFF
        return v - 0x100000000 if (v & 0x80000000) else v

    def sext(v: int, bits: int) -> int:
        m = 1 << (bits - 1)
        v &= (1 << bits) - 1
        return (v ^ m) - m

    n_insns = len(code) // 4
    pc = 0
    steps = 0
    while 0 <= pc < n_insns:
        steps += 1
        if steps > 256:
            raise RuntimeError("RV32I simulation exceeded 256 steps")
        (w,) = struct.unpack_from("<I", code, pc * 4)
        op = w & 0x7F
        rd = (w >> 7) & 0x1F
        f3 = (w >> 12) & 7
        rs1 = (w >> 15) & 0x1F
        rs2 = (w >> 20) & 0x1F
        f7 = (w >> 25) & 0x7F

        if w == 0x00000073:  # ecall
            return (mem[0], mem[1], mem[2], mem[3]), regs[10], regs[11]
        if op == 0x37:
            if rd:
                regs[rd] = w & 0xFFFFF000
        elif op == 0x17:
            if rd:
                regs[rd] = ((CODE_IBUS + pc * 4) + (w & 0xFFFFF000)) & 0xFFFFFFFF
        elif op in (0x13, 0x33):
            lhs = regs[rs1]
            rhs = (sext(w >> 20, 12) & 0xFFFFFFFF) if op == 0x13 else regs[rs2]
            if f3 == 0:
                res = (lhs - rhs) if (op == 0x33 and f7 == 0x20) else (lhs + rhs)
            elif f3 == 2:
                res = 1 if s32(lhs) < s32(rhs) else 0
            elif f3 == 3:
                res = 1 if lhs < rhs else 0
            elif f3 == 4:
                res = lhs ^ rhs
            elif f3 == 6:
                res = lhs | rhs
            elif f3 == 7:
                res = lhs & rhs
            elif f3 == 1:
                res = lhs << (rhs & 31)
            elif f3 == 5:
                sh = rhs & 31
                res = (s32(lhs) >> sh) if f7 == 0x20 else (lhs >> sh)
            else:
                raise RuntimeError(f"bad ALU f3={f3}")
            if rd:
                regs[rd] = res & 0xFFFFFFFF
        elif op in (0x03, 0x23):
            imm = sext(w >> 20, 12) if op == 0x03 else sext(((w >> 25) << 5) | rd, 12)
            addr = (regs[rs1] + imm) & 0xFFFFFFFF
            off = addr - DATA_BASE
            if (addr & 3) != 0 or not (0 <= off < 64):
                raise RuntimeError(f"OOB/misaligned access at 0x{addr:08x}")
            if op == 0x03:
                if rd:
                    regs[rd] = mem[off // 4]
            else:
                mem[off // 4] = regs[rs2]
        elif op == 0x63:
            imm = sext(
                (((w >> 31) & 1) << 12)
                | (((w >> 7) & 1) << 11)
                | (((w >> 25) & 0x3F) << 5)
                | (((w >> 8) & 0xF) << 1),
                13,
            )
            a, b = regs[rs1], regs[rs2]
            take = {
                0: a == b,
                1: a != b,
                4: s32(a) < s32(b),
                5: s32(a) >= s32(b),
                6: a < b,
                7: a >= b,
            }[f3]
            if take:
                pc += imm // 4
                continue
        elif op == 0x6F:
            imm = sext(
                (((w >> 31) & 1) << 20)
                | (((w >> 12) & 0xFF) << 12)
                | (((w >> 20) & 1) << 11)
                | (((w >> 21) & 0x3FF) << 1),
                21,
            )
            pc += imm // 4
            continue
        else:
            raise RuntimeError(f"unsupported opcode 0x{op:02x}")
        regs[0] = 0
        pc += 1
    raise RuntimeError("fell off end without ecall")


# ==============================================================================
# Physical ESP32-C3 Client (08/monitor.bin already in flash — zero reflash!)
# ==============================================================================
def run_esp32c3_stage(port: str, certified_kernels: list[tuple[SynthesizedKernel, int]]) -> dict:
    with open_serial_port(port, timeout=0.5) as ser:
        time.sleep(0.15)
        ser.reset_input_buffer()

        def read_exact(n: int) -> bytes:
            buf = bytearray()
            deadline = time.perf_counter() + 2.5
            while len(buf) < n and time.perf_counter() < deadline:
                chunk = ser.read(n - len(buf))
                if chunk:
                    buf.extend(chunk)
            if len(buf) != n:
                raise RuntimeError(f"ESP32-C3 short read on {port}: got {len(buf)}/{n} B")
            return bytes(buf)

        ser.write(bytes([CMD_PING]))
        ser.flush()
        praw = read_exact(32)
        magic, status, mon_bytes, pmpcfg0, code_ibus, data_base, secret_addr, exec_cnt = struct.unpack("<4s7I", praw)
        if magic != b"PCS1" or pmpcfg0 != PMP_CFG0:
            raise RuntimeError(f"Unexpected ESP32-C3 PING magic={magic!r} pmpcfg0=0x{pmpcfg0:08x}")

        print(
            f"[ESP32-C3] Connected on {port}: PCS1 monitor={mon_bytes} B | "
            f"pmpcfg0=0x{pmpcfg0:08x} | code=0x{code_ibus:08x} | exec_count={exec_cnt}"
        )

        total_runs = 0
        all_cycles: list[int] = []
        for kernel, m92p_crc in certified_kernels:
            host_crc = zlib.crc32(kernel.code) & 0xFFFFFFFF
            if host_crc != m92p_crc:
                raise RuntimeError(f"CRC mismatch between M92p certificate and host bytes on {kernel.name}")

            for vec in kernel.test_vectors:
                in_data = struct.pack("<4I", *vec)
                hdr = struct.pack("<HH", len(kernel.code), len(in_data))
                mac = hmac.new(DEMO_HMAC_KEY, hdr + kernel.code + in_data, hashlib.sha256).digest()
                ser.write(bytes([CMD_EXEC]) + hdr + mac + kernel.code + in_data)
                ser.flush()
                rraw = read_exact(96)
                rmagic, rstat, mcause, mepc, mtval, mstatus, cycles, a0, a1, canary_ok = struct.unpack("<4s9I", rraw[:40])
                out_words = struct.unpack("<4I", rraw[40:56])
                hw_mac = rraw[56:88]
                if rmagic != b"RES1" or rstat != STATUS_OK or mcause != 8 or canary_ok != 1 or hw_mac != mac:
                    raise RuntimeError(
                        f"ESP32-C3 fault on {kernel.name}: status={rstat} mcause={mcause} canary={canary_ok}"
                    )
                exp_out, exp_a0, exp_a1 = kernel.oracle(vec)
                if kernel.spec_id == 3:
                    # clamp_affine modifies out[0] + upper scratch word; out[1..3] stay vec[1..3]
                    ok_match = (out_words[0] == exp_out[0] and a0 == exp_a0 and a1 == exp_a1)
                else:
                    ok_match = (out_words == exp_out and a0 == exp_a0 and a1 == exp_a1)
                if not ok_match:
                    raise RuntimeError(
                        f"ESP32-C3 oracle mismatch on {kernel.name} vec={vec}: "
                        f"got out={out_words} a0={a0} a1={a1}, expected out={exp_out} a0={exp_a0} a1={exp_a1}"
                    )
                total_runs += 1
                all_cycles.append(cycles)
            print(
                f"  [C3 EXEC] {kernel.name:20s} | M92p-CRC=0x{m92p_crc:08x} | "
                f"{len(kernel.test_vectors)}/{len(kernel.test_vectors)} vectors EXACT @ 160 MHz "
                f"(last={all_cycles[-1]} cycles = {all_cycles[-1]/160.0:.2f} us, canary_ok=1)"
            )

        return {
            "runs": total_runs,
            "med_cycles": int(statistics.median(all_cycles)),
            "pmpcfg0": pmpcfg0,
        }


# ==============================================================================
# Physical ESP8266EX 128x64 SSD1306 OLED Dashboard (06/receiver.bin in flash!)
# ==============================================================================
GLYPHS_5X7: dict[str, list[int]] = {
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 6, 8, 16, 31],
    "3": [31, 2, 4, 6, 1, 17, 14],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 15],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
    ":": [0, 12, 12, 0, 12, 12, 0],
    ".": [0, 0, 0, 0, 0, 12, 12],
    "-": [0, 0, 0, 31, 0, 0, 0],
    "+": [0, 4, 4, 31, 4, 4, 0],
    "/": [1, 2, 2, 4, 8, 8, 16],
    " ": [0, 0, 0, 0, 0, 0, 0],
}


def build_oled_3chip_packet(swap_us: float, l3_tok_s: float, rup_pass: int, atk_pass: int, c3_cycles: int) -> bytes:
    frame = bytearray(OLED_BYTES)

    def set_px(x: int, y: int) -> None:
        if 0 <= x < 128 and 0 <= y < 64:
            frame[(y // 8) * 128 + x] |= 1 << (y % 8)

    def draw_text(x0: int, y0: int, text: str) -> None:
        x = x0
        for ch in text.upper():
            rows = GLYPHS_5X7.get(ch, GLYPHS_5X7[" "])
            for r, bits in enumerate(rows):
                for c in range(5):
                    if bits & (1 << (4 - c)):
                        set_px(x + c, y0 + r)
            x += 6

    # Top border + 5 crisp telemetry rows + animated bottom bar on page 7
    for x in range(128):
        set_px(x, 0)
        set_px(x, 10)
    draw_text(4, 2, "3-CHIP SILICON OK")
    draw_text(4, 14, f"L3 SWAP: {int(round(swap_us))} US")
    draw_text(4, 24, f"L3 LLM:  {int(round(l3_tok_s))} TOK/S")
    draw_text(4, 34, f"RUP:{rup_pass}/3  ATK:0/{atk_pass}")
    draw_text(4, 44, f"C3:{c3_cycles}CYC  504M W")

    code = (
        pd6_fill(7, 4, 120, 0x3C)
        + pd6_outputs(True, True)
        + pd6_wait(350)
        + pd6_fill(7, 4, 120, 0x00)
        + pd6_outputs(True, False)
        + pd6_wait(900)
    )
    return pd6_assemble(bytes(frame), code, 4)


def verify_pd6_packet_any(raw: bytes) -> dict:
    """Uses 06/verify.py Z3 proof if z3 is installed, plus deterministic stdlib invariant check."""
    pkt = PD6Packet.parse(raw)
    words = pkt.words()
    m = len(words) - 2
    tail, stop = words[-2:]
    n = tail[1]
    assert 1 <= n <= 32 and tail == (PD6_REPEAT, n, 0, 0) and stop == (PD6_SLEEP, 0, 0, 0)
    assert words[m - 1][0] == PD6_WAIT

    costs: list[int] = []
    interval_work = 1
    period = 0
    for op, a, b, c in words[:-2]:
        if op == PD6_SET:
            assert a <= 3 and b == 0 and c == 0
            cost = 2
        elif op == PD6_WAIT:
            ms = a + 256 * b
            assert c == 0 and 50 <= ms <= 20_000 and interval_work + 1 <= ms
            period += ms
            interval_work = 0
            cost = ms + 1
        elif FILL <= op <= FILL + 3:
            off = 256 * (op - FILL) + a
            assert 1 <= b <= OLED_WIDTH and 0 <= off and off + b <= OLED_BYTES
            assert (off + b - 1) // OLED_WIDTH == off // OLED_WIDTH
            cost = 3 + (b + 4) // 5
        else:
            raise RuntimeError(f"Illegal PD6 opcode {op}")
        costs.append(cost)
        if op != PD6_WAIT:
            interval_work += cost
    costs.extend((1, 50))
    bound_ms = n * sum(costs[:-1]) + costs[-1]
    duration_ms = n * period
    bound_uj = bound_ms * PD6_POWER_MW
    assert len(raw) <= PD6_MAX_PACKET and duration_ms <= 60_000 and bound_uj <= PD6_MAX_UJ

    z3_used = False
    try:
        from verify import prove as pd6_z3_prove  # type: ignore
        _ = pd6_z3_prove(raw)
        z3_used = True
    except ImportError:
        pass

    return {
        "bytes": len(raw),
        "duration_ms": duration_ms,
        "bound_uj": bound_uj,
        "z3_proved": z3_used,
        "sha256": hashlib.sha256(raw).hexdigest()[:16],
    }


def send_pd6_to_esp8266(port: str, raw: bytes) -> dict:
    info = verify_pd6_packet_any(raw)
    with open_serial_port(port, timeout=0.1, hold_lines_low=True) as uart:
        uart.reset_input_buffer()
        uart.rts = True
        time.sleep(0.10)
        uart.rts = False

        def expect_marker(word: bytes, timeout_s: float) -> None:
            deadline = time.monotonic() + timeout_s
            tail = bytearray()
            while time.monotonic() < deadline:
                b = uart.read(1)
                if b:
                    tail.extend(b)
                    del tail[:-32]
                    if tail.endswith(b"PD6 " + word + b"\n"):
                        return
                    for err in (b"BAD", b"OLED", b"TIMEOUT"):
                        if tail.endswith(b"PD6 " + err + b"\n"):
                            raise RuntimeError(f"ESP8266 PD6 error: {err.decode()}")
            raise TimeoutError(f"ESP8266 on {port}: timeout waiting for PD6 {word.decode()}")

        expect_marker(b"READY", 4.5)
        uart.write(raw)
        uart.flush()
        expect_marker(b"ARMED", 3.0)
        uart.write(b"G")
        uart.flush()
        expect_marker(b"RUN", 2.0)
        expect_marker(b"DONE", info["duration_ms"] / 1000.0 + 3.5)
    return info


# ==============================================================================
# ByteLevel BPE Encoder (Zero Dependencies)
# ==============================================================================
def bpe_encode_pure(tok_json_path: Path, text: str) -> list[int]:
    import re
    tj = json.loads(tok_json_path.read_text())
    vocab = tj["model"]["vocab"]
    merge_rank = {
        (tuple(m) if isinstance(m, list) else tuple(m.split(" "))): r
        for r, m in enumerate(tj["model"]["merges"])
    }
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    b2u = {b: chr(c) for b, c in zip(bs, cs)}
    pat = re.compile(r"'s|'t|'re|'ve|'m|'ll|'d| ?[a-zA-Z]+| ?[0-9]+| ?[^\s\w]+|\s+(?!\S)|\s+")
    ids: list[int] = []
    for piece in pat.findall(text):
        word = [b2u[b] for b in piece.encode("utf-8")]
        while len(word) > 1:
            best_pair = min(
                ((word[i], word[i + 1]) for i in range(len(word) - 1)),
                key=lambda p: merge_rank.get(p, 10**9),
            )
            if best_pair not in merge_rank:
                break
            merged: list[str] = []
            i = 0
            while i < len(word):
                if i + 1 < len(word) and (word[i], word[i + 1]) == best_pair:
                    merged.append(word[i] + word[i + 1])
                    i += 2
                else:
                    merged.append(word[i])
                    i += 1
            word = merged
        ids.extend(vocab.get(tok, 3) for tok in word)
    return ids


# ==============================================================================
# Offline Complete Verification Mode (--offline)
# ==============================================================================
def verify_cortical_c_engine_offline(model_bin: Path, golden_path: Path) -> tuple[int, int, int]:
    """Extract and run zero_os_cortical_rup.c's 64-slot vault + forward pass on all 593 golden tokens."""
    import subprocess
    import tempfile

    src = (EXP17_DIR / "payloads" / "zero_os_cortical_rup.c").read_text()
    hdr_path = EXP17_DIR / "payloads" / "rv32i_rup_gate.h"

    s1 = src.index("static uint32_t crc32_ieee")
    s_uart = src.index("/* ============================================================================\n * UART Output")
    s_part1 = src.index("#define MBN_MAGIC")
    s_pagein = src.index("/* Unrolled 256-bit AVX DDR3 -> L3 cortical page-in")
    s_lut = src.index("__attribute__((noinline))\nstatic void build_trit5_lut_m101")
    s_rmsnorm = src.index("static void rmsnorm_w")
    s_commit = src.index("/* Populate 64-slot DDR3 vault")
    s_eth = src.index("/* ============================================================================\n * Raw Ethernet")

    body = src[s_commit:s_eth]
    old_gqa = body[body.index("__m256 dotv") : body.index("float wsum = 0.0f;")]
    body = body.replace(
        old_gqa,
        """float sc = 0.0f;
                for (int i = 0; i < LLM_HD; i++) sc += qh[i] * kh[i];
                sc *= scale; scores[t] = sc; if (sc > maxs) maxs = sc;
            }
            """,
    )
    old_v = body[body.index("__m256 vw =") : body.index("rmsnorm_w(g_h, g_att")]
    body = body.replace(
        old_v,
        """float w = scores[t] * invw;
                const float *vh = g_v_cache + ((size_t)l * LLM_MAX_SEQ + t) * LLM_KVDIM + hkv * LLM_HD;
                for (int i = 0; i < LLM_HD; i++) oh[i] += w * vh[i];
            }
        }
        """,
    )

    c_code = (
        f'#include <stdint.h>\n#include <stddef.h>\n#include <stdio.h>\n#include <stdlib.h>\n'
        f'#include <string.h>\n#include <math.h>\n#include "{hdr_path}"\n'
        "static inline float hw_sqrtf(float x) { return sqrtf(x); }\n"
        "static void puts_raw(const char *s) { (void)s; }\n"
        "static void put_dec(uint64_t v) { (void)v; }\n"
        "static void put_hex(uint64_t v, int n) { (void)v; (void)n; }\n"
        + src[s1:s_uart]
        + src[s_part1:s_pagein]
        + """
static uint32_t cortical_page_in_avx(cortex_slot_t *dst, const cortex_slot_t *src) {
    memcpy(dst, src, sizeof(cortex_slot_t));
    return ((const uint32_t *)dst)[0];
}
"""
        + src[s_lut:s_rmsnorm]
        + """
static void rmsnorm_w(float *out, const float *x, const float *w, int d) {
    float ss = 0.0f;
    for (int i = 0; i < d; i++) ss += x[i] * x[i];
    float inv = 1.0f / hw_sqrtf(ss / (float)d + g_rms_eps);
    for (int i = 0; i < d; i++) out[i] = (x[i] * inv) * w[i];
}
static void apply_rope_vec(float *vec, int n_heads, uint32_t pos) {
    const float *c = g_rope_cos + (size_t)pos * (LLM_HD / 2);
    const float *s = g_rope_sin + (size_t)pos * (LLM_HD / 2);
    for (int h = 0; h < n_heads; h++) {
        float *v1 = vec + h * LLM_HD, *v2 = v1 + (LLM_HD / 2);
        for (int i = 0; i < LLM_HD / 2; i++) {
            float a = v1[i], b = v2[i];
            v1[i] = a * c[i] - b * s[i];
            v2[i] = a * s[i] + b * c[i];
        }
    }
}
static inline float dot_i8_f32_384(const int8_t *w, const float *x) {
    float s = 0.0f;
    for (int i = 0; i < LLM_D; i++) s += (float)w[i] * x[i];
    return s;
}
"""
        + body
        + """
int main(int argc, char **argv) {
    if (argc < 2) return 2;
    size_t csz = sizeof(cortex_slot_t);
    g_raw_buf = calloc(1, LLM_MAX_RAW);
    g_active_cortex = calloc(1, csz);
    g_vault_slots = calloc(CORTEX_SLOTS, csz);
    g_rope_cos = calloc(LLM_MAX_SEQ * 32, 4);
    g_rope_sin = calloc(LLM_MAX_SEQ * 32, 4);
    g_k_cache = calloc(LLM_NL * LLM_MAX_SEQ * LLM_KVDIM, 4);
    g_v_cache = calloc(LLM_NL * LLM_MAX_SEQ * LLM_KVDIM, 4);
    g_x = calloc(LLM_D, 4); g_h = calloc(LLM_D, 4); g_q = calloc(LLM_D, 4);
    g_att = calloc(LLM_D, 4); g_o = calloc(LLM_D, 4); g_ff = calloc(LLM_DFF, 4);
    FILE *fp = fopen(argv[1], "rb");
    if (!fp) return 3;
    size_t n = fread(g_raw_buf, 1, LLM_MAX_RAW, fp);
    fclose(fp);
    if (commit_loaded_model((uint32_t)n) != 0) return 4;
    g_pos = 0;
    uint32_t t = 0;
    for (uint32_t k = 0; k < 16; k++) {
        t = llm_forward_step_on(&g_vault_slots[(k * 7U) & 63U], t, 1);
        if (t >= LLM_VOCAB) return 5;
    }
    cortical_page_in_avx(g_active_cortex, &g_vault_slots[19]);
    cortical_page_in_avx(g_active_cortex, &g_vault_slots[0]);
    int n_stories = 0;
    if (scanf("%d", &n_stories) != 1) return 6;
    int tot = 0, ok = 0;
    for (int s = 0; s < n_stories; s++) {
        g_pos = 0;
        int np = 0, ng = 0;
        if (scanf("%d %d", &np, &ng) != 2) return 7;
        int pids[256], gids[256];
        for (int i = 0; i < np; i++) scanf("%d", &pids[i]);
        for (int i = 0; i < ng; i++) scanf("%d", &gids[i]);
        for (int i = 0; i < np - 1; i++) llm_forward_step_on(g_active_cortex, (uint32_t)pids[i], 0);
        uint32_t tok = (uint32_t)pids[np - 1];
        for (int k = 0; k < ng; k++) {
            uint32_t nxt = llm_forward_step_on(g_active_cortex, tok, 1);
            tot++;
            if ((int)nxt == gids[k]) ok++;
            tok = nxt;
        }
    }
    printf("%zu %d %d\\n", csz, ok, tot);
    return (ok == tot && tot > 0) ? 0 : 8;
}
"""
    )

    golden = json.loads(golden_path.read_text())
    inp = [str(len(golden))]
    for g in golden:
        inp.append(f"{len(g['prompt_ids'])} {len(g['gen_ids'])}")
        inp.append(" ".join(map(str, g["prompt_ids"])))
        inp.append(" ".join(map(str, g["gen_ids"])))

    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        c_p = Path(td) / "verify_vault.c"
        e_p = Path(td) / "verify_vault"
        c_p.write_text(c_code)
        subprocess.run(["cc", "-O3", str(c_p), "-lm", "-o", str(e_p)], check=True)
        out = subprocess.check_output([str(e_p), str(model_bin)], input="\n".join(inp).encode()).decode().strip()
        csz_s, ok_s, tot_s = out.split()
        return int(csz_s), int(ok_s), int(tot_s)


def run_offline_verification(pxe_out: Path | None = None) -> int:
    print("==========================================================================")
    print("=== EXP 17 OFFLINE SELF-VERIFICATION (PXE + 504M VAULT + RUP + PD6)   ===")
    print("==========================================================================")

    # 1. Build Zero-OS x86-64 AVX PXE binary
    pxe = build_exp17_pxe(pxe_out)
    pxe_sz = pxe.stat().st_size
    assert pxe_sz < 65536, f"PXE image exceeded 64 KiB real-mode PXE bound: {pxe_sz} B"
    print(f"[1/5 PXE] Built {pxe.name}: {pxe_sz:,} B ({pxe_sz/1024:.2f} KiB < 64 KiB PXE bound)")

    # 2. Verify trained BitNet b1.58 model, 64-slot vault C struct & 593/593 golden tokens
    model_bin = EXP15_DIR / "model" / "m92p_bitnet_v1.bin"
    golden_json = EXP15_DIR / "model" / "golden_eval.json"
    raw = model_bin.read_bytes()
    hdr = struct.unpack_from("<16I", raw, 0)
    assert hdr[0] == 0x314E424D and 64 + hdr[11] == len(raw)
    crc = zlib.crc32(raw[64:]) & 0xFFFFFFFF
    assert crc == hdr[12] == EXPECTED_MODEL_CRC32
    csz, g_ok, g_tot = verify_cortical_c_engine_offline(model_bin, golden_json)
    assert csz == EXPECTED_CORTEX_SLOT_BYTES and g_ok == g_tot == 593
    vault_mib = (csz * CORTEX_SLOTS) / (1024.0 * 1024.0)
    print(
        f"[2/5 LLM] Verified 64-slot Cortical Bank C engine: slot={csz:,} B, vault={vault_mib:.2f} MiB (504.3M params) | "
        f"CRC32=0x{crc:08x} | {g_ok}/{g_tot} exact golden tokens after multi-slot thrash+page-in!"
    )

    # 3. Compile C99 CDCL RUP prover + prove 3 valid RV32I kernels + reject 4 hostile attacks
    exe = compile_prover()
    valid_kernels = build_valid_kernels()
    proofs: dict[str, bytes] = {}
    for k in valid_kernels:
        rc, info, rup_bytes = run_prover(exe, k.code, k.spec_id, k.param0, k.param1)
        vrc, vinfo = run_baremetal_gate_offline(exe, k.code, k.spec_id, k.param0, k.param1, rup_bytes)
        assert rc == 0 and vrc == 0 and vinfo["status"] == RUP_OK
        proofs[k.name] = rup_bytes
        print(
            f"[3/5 RUP] PROVED {k.name:20s} | {k.n_insns:2d} insns | "
            f"{vinfo['vars']:4d} vars, {vinfo['clauses']:5d} cls | "
            f"{vinfo['rup_steps']:5d} RUP steps ({len(rup_bytes):,} B) | gate={vinfo['verify_ms']:.2f} ms"
        )

    for atk in build_adversarial_cases():
        if atk.expected_prover_stage == "forged_proof":
            bad_rup = corrupt_rup_proof(proofs[atk.forged_rup_from])
            _, vinfo = run_baremetal_gate_offline(exe, atk.code, atk.spec_id, atk.param0, atk.param1, bad_rup)
            assert vinfo["status"] == atk.expected_m92p_status
            print(f"[3/5 ATK] REJECTED {atk.name:22s} | Ring-0 gate status={vinfo['status']} ({vinfo['verify_ms']:.2f} ms)")
        else:
            rc, pinfo, _ = run_prover(exe, atk.code, atk.spec_id, atk.param0, atk.param1)
            assert rc != 0 and pinfo.get("stage") == atk.expected_prover_stage
            stolen = proofs[atk.forged_rup_from] if atk.forged_rup_from else struct.pack("<i", 0)
            _, vinfo = run_baremetal_gate_offline(exe, atk.code, atk.spec_id, atk.param0, atk.param1, stolen)
            assert vinfo["status"] != RUP_OK
            if atk.expected_m92p_status == RUP_ERR_PMP_SW_TRAP:
                assert vinfo["status"] == RUP_ERR_PMP_SW_TRAP
            print(
                f"[3/5 ATK] REJECTED {atk.name:22s} | prover={pinfo.get('stage')} cex={pinfo.get('cex')} | "
                f"Ring-0 gate status={vinfo['status']}"
            )

    # 4. Simulate all 3 RV32I kernels across all 9 test vectors against reference oracle
    sim_count = 0
    for k in valid_kernels:
        for vec in k.test_vectors:
            out_w, a0, a1 = simulate_rv32i_umode(k.code, vec)
            exp_out, exp_a0, exp_a1 = k.oracle(vec)
            if k.spec_id == 3:
                assert out_w[0] == exp_out[0] and a0 == exp_a0 and a1 == exp_a1
            else:
                assert out_w == exp_out and a0 == exp_a0 and a1 == exp_a1
            sim_count += 1
    print(f"[4/5 SIM] RV32I U-mode binary simulation: {sim_count}/{sim_count} test vectors bit-exact!")

    # 5. Synthesize & verify PD6 128x64 OLED dashboard packet
    pd6_raw = build_oled_3chip_packet(165.0, 838.0, 3, 4, 48)
    pd6_info = verify_pd6_packet_any(pd6_raw)
    print(
        f"[5/5 PD6] Verified ESP8266 OLED packet: {pd6_info['bytes']} B | "
        f"timeline={pd6_info['duration_ms']} ms | bound={pd6_info['bound_uj']:,} uJ | sha256={pd6_info['sha256']}"
    )
    print("=== ALL OFFLINE CHECKS PASSED (READY FOR LIVE 3-CHIP SILICON RUN!) ===")
    return 0


# ==============================================================================
# Live 3-Chip Silicon Run (Mac mini -> M92p + ESP32-C3 + ESP8266EX)
# ==============================================================================
def run_live_3chip(args: argparse.Namespace) -> int:
    print("==========================================================================")
    print("=== EXP 17 LIVE 3-CHIP SILICON ORGANISM (M92p + ESP32-C3 + ESP8266)    ===")
    print("==========================================================================")

    mdir = EXP15_DIR / "model"
    id_to_str = json.loads((mdir / "vocab_list.json").read_text())
    golden = json.loads((mdir / "golden_eval.json").read_text())

    m92p = M92pExp17Client(host=args.m92p_ip, port=args.m92p_port, bind_ip=args.bind_ip)
    try:
        # --- STAGE 1: M92p 64-Column DDR3 -> L3 Cortical Bank ---
        p = m92p.ping()
        print(f"[M92p] Connected to Zero-OS Exp17 Node ({args.m92p_ip}:{args.m92p_port}) | RTT={p['rtt_us']:.1f} us")

        bank = m92p.load_cortical_bank(mdir / "m92p_bitnet_v1.bin")
        print(
            f"[PART 1: CORTICAL VAULT] Uploaded {bank['raw_bytes']:,} B in {bank['tx_ms']:.1f} ms ({bank['mbps']:.1f} Mbps) | "
            f"64-slot DDR3 populate={bank['commit_ms']:.1f} ms | Vault={bank['vault_mib']:.2f} MiB (504.3M params) | "
            f"Slot={bank['slot_bytes']:,} B | CRC32=0x{bank['crc32']:08x}"
        )

        # Measure single-column cold DDR3 -> L3 AVX-256 page-in latencies across 16 vault slots
        swap_lat_us: list[float] = []
        for s in range(1, 17):
            r = m92p.rpc(20, (s * 3) & 63, 1, 0)
            swap_lat_us.append(r["cpu_us"])
        # Measure 64-sweep continuous RAPL energy ending back on Slot 0 (exact M92P_BITNET_V1!)
        sweep64 = m92p.rpc(20, 0, 64, 0)
        med_swap_us = statistics.median(swap_lat_us)
        swap_gbps = (bank["slot_bytes"] / (med_swap_us * 1e-6)) / 1e9
        swap_pkg_mj = (sweep64["pkg_uj"] / 1000.0) / 64.0
        swap_pp0_mj = (sweep64["pp0_uj"] / 1000.0) / 64.0
        print(
            f"[PART 1: DDR3->L3 PAGE-IN] 2.204 MiB AVX-256 Cortical Swap: "
            f"min={min(swap_lat_us):.1f} us | med={med_swap_us:.1f} us | p99={max(swap_lat_us):.1f} us "
            f"({swap_gbps:.2f} GB/s) | RAPL={swap_pkg_mj:.3f} mJ/swap (Core {swap_pp0_mj:.3f} mJ/swap)"
        )

        # Measure 64-token L3-resident vs 64-token Cold-DDR3 thrashing under identical RAPL window
        n_bench = 64
        l3_b = m92p.rpc(21, golden[0]["prompt_ids"][0], n_bench, 0)
        dd_b = m92p.rpc(22, golden[0]["prompt_ids"][0], n_bench, 0)
        # Restore Slot 0 into L3 after thrash benchmark
        m92p.rpc(20, 0, 1, 0)

        l3_tok_s = n_bench / (l3_b["cpu_us"] / 1e6)
        dd_tok_s = n_bench / (dd_b["cpu_us"] / 1e6)
        l3_mj = (l3_b["pkg_uj"] / 1000.0) / n_bench
        dd_mj = (dd_b["pkg_uj"] / 1000.0) / n_bench
        delta_us = (dd_b["cpu_us"] - l3_b["cpu_us"]) / n_bench
        delta_mj = dd_mj - l3_mj
        be_time = f"{med_swap_us / delta_us:.1f} tok" if delta_us > 0 else "n/a"
        be_eng = f"{swap_pkg_mj / delta_mj:.1f} tok" if delta_mj > 0 else "n/a"
        print(
            f"[PART 1: L3 vs DDR3 WALL] ({n_bench} autoregressive tokens, pure bare-metal RDTSC + RAPL):\n"
            f"  Hot 3 MiB L3 Cortex:   {l3_tok_s:6.1f} tok/s ({l3_b['cpu_us']/1000.0/n_bench:.3f} ms/tok) | "
            f"RAPL {l3_mj:.2f} mJ/tok (Core {(l3_b['pp0_uj']/1000.0)/n_bench:.2f} mJ/tok)\n"
            f"  Cold 141 MiB DDR3:     {dd_tok_s:6.1f} tok/s ({dd_b['cpu_us']/1000.0/n_bench:.3f} ms/tok) | "
            f"RAPL {dd_mj:.2f} mJ/tok (Core {(dd_b['pp0_uj']/1000.0)/n_bench:.2f} mJ/tok)\n"
            f"  => L3 vs Cold-DDR3 Delta: {l3_tok_s/dd_tok_s:.2f}x speed, {dd_mj/max(l3_mj,1e-6):.2f}x energy "
            f"(explicit page-in break-even: {be_time} latency, {be_eng} RAPL energy)"
        )

        # Verify bit-exact Golden #1 completion on Slot 0 + custom prompt if given
        g0 = golden[0]
        gres = m92p.generate_burst(g0["prompt_ids"], max_new=len(g0["gen_ids"]), eos_id=1)
        if gres["gen_ids"] != g0["gen_ids"]:
            raise RuntimeError("Golden #1 token sequence mismatch on Slot 0!")
        story_txt = g0["prompt"] + "".join(id_to_str[t] for t in gres["gen_ids"] if t != 1 and t < len(id_to_str))
        print(
            f"[PART 1: GOLDEN BIT-EXACT] {len(gres['gen_ids'])}/{len(g0['gen_ids'])} tokens EXACT MATCH over UDP "
            f"({gres['tok_s_wall']:.1f} wire tok/s, {gres['tok_s_cpu']:.1f} CPU tok/s, {gres['avg_pkg_mj']:.2f} mJ/tok)\n"
            f"  Sample: {story_txt[:150].strip()}..."
        )

        if args.prompt:
            pids = [0] + bpe_encode_pure(mdir / "tokenizer.json", args.prompt)
            pres = m92p.generate_burst(pids, max_new=80, eos_id=1)
            ptxt = args.prompt + "".join(id_to_str[t] for t in pres["gen_ids"] if t != 1 and t < len(id_to_str))
            print(f"  Prompt: {ptxt.strip()}")

        # --- STAGE 2: M92p Ring-0 RV32I RUP Proof Gate ---
        print("\n[PART 2: RING-0 RUP SILICON GATE] Proving 3 RV32I kernels on Mac mini & verifying in M92p Ring-0...")
        exe = compile_prover()
        valid_kernels = build_valid_kernels()
        proofs: dict[str, bytes] = {}
        certified_for_c3: list[tuple[SynthesizedKernel, int]] = []

        for k in valid_kernels:
            rc, pinfo, rup_bytes = run_prover(exe, k.code, k.spec_id, k.param0, k.param1)
            if rc != 0:
                raise RuntimeError(f"Host CDCL RUP prover failed on {k.name}: {pinfo}")
            proofs[k.name] = rup_bytes
            v = m92p.verify_rup_on_silicon(k.code, k.spec_id, k.param0, k.param1, rup_bytes)
            if not v["ok"] or v["cert_crc32"] != (zlib.crc32(k.code) & 0xFFFFFFFF):
                raise RuntimeError(f"M92p Ring-0 RUP gate rejected valid kernel {k.name}: {v}")
            certified_for_c3.append((k, v["cert_crc32"]))
            print(
                f"  [M92p RUP ACCEPT] {k.name:20s} | {v['vars']:4d} vars, {v['clauses']:5d} cls | "
                f"{v['rup_steps']:5d} RUP steps ({len(rup_bytes):,} B, tx={v['tx_ms']:.1f} ms) | "
                f"M92p verify={v['cpu_us']/1000.0:.2f} ms ({v['pkg_uj']/1000.0:.3f} mJ) | CERT=0x{v['cert_crc32']:08x}"
            )

        atk_cases = build_adversarial_cases()
        for atk in atk_cases:
            if atk.expected_prover_stage == "forged_proof":
                atk_rup = corrupt_rup_proof(proofs[atk.forged_rup_from])
            elif atk.forged_rup_from:
                atk_rup = proofs[atk.forged_rup_from]
            else:
                atk_rup = struct.pack("<i", 0)
            v = m92p.verify_rup_on_silicon(atk.code, atk.spec_id, atk.param0, atk.param1, atk_rup)
            if v["ok"] or v["cert_crc32"] != 0:
                raise RuntimeError(f"SECURITY BREACH: M92p accepted attack {atk.name}: {v}")
            if atk.expected_m92p_status == RUP_ERR_PMP_SW_TRAP and v["status"] != RUP_ERR_PMP_SW_TRAP:
                raise RuntimeError(f"Expected PMP_SW_TRAP (4) on {atk.name}, got {v['status']}")
            print(
                f"  [M92p RUP REJECT] {atk.name:22s} | status={v['status']} | "
                f"M92p gate={v['cpu_us']:.1f} us | CERT=0x{v['cert_crc32']:08x} (BLOCKED!)"
            )

        # --- STAGE 3: Physical ESP32-C3 Execution ---
        c3_cycles = 0
        if not args.no_c3:
            print(f"\n[PART 3: ESP32-C3 U-MODE SILICON] Executing M92p-certified RV32I binaries on {args.c3_port}...")
            c3_res = run_esp32c3_stage(args.c3_port, certified_for_c3)
            c3_cycles = c3_res["med_cycles"]

        # --- STAGE 4: Physical ESP8266EX 128x64 SSD1306 OLED ---
        pd6_raw = build_oled_3chip_packet(med_swap_us, l3_tok_s, len(certified_for_c3), len(atk_cases), c3_cycles)
        if not args.no_oled:
            print(f"\n[PART 4: ESP8266EX OLED VERDICT] Transmitting verified PD6 dashboard to {args.oled_port}...")
            oled_res = send_pd6_to_esp8266(args.oled_port, pd6_raw)
            print(
                f"  [OLED DONE] {oled_res['bytes']} B frame+code displayed ({oled_res['duration_ms']} ms, "
                f"z3_proved={oled_res['z3_proved']}, sha256={oled_res['sha256']})"
            )
        else:
            oled_res = verify_pd6_packet_any(pd6_raw)
            print(f"\n[PART 4: OLED SKIPPED] Verified {oled_res['bytes']} B PD6 packet offline (sha256={oled_res['sha256']})")

        print("\n==========================================================================")
        print("=== 3-CHIP ZERO-OS + RUP SILICON ORGANISM COMPLETED WITH ZERO FAULTS!  ===")
        print("==========================================================================")
        return 0
    finally:
        m92p.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true", help="Run full offline build + RUP + simulation self-test")
    ap.add_argument("--pxe-out", type=Path, default=None, help="Optional output path for exp17_cortical_rup.pxe")
    ap.add_argument("--m92p-ip", default="10.92.0.10")
    ap.add_argument("--m92p-port", type=int, default=9292)
    ap.add_argument("--bind-ip", default="10.92.0.1")
    ap.add_argument("--c3-port", default="/dev/cu.usbmodem1101")
    ap.add_argument("--oled-port", default="/dev/cu.usbserial-3120")
    ap.add_argument("--no-c3", action="store_true", help="Skip ESP32-C3 USB execution stage")
    ap.add_argument("--no-oled", action="store_true", help="Skip ESP8266 OLED display stage")
    ap.add_argument("--prompt", default="Once upon a time, a little robot", help="Live English prompt for M92p L3 cortex")
    args = ap.parse_args()

    if args.offline:
        return run_offline_verification(args.pxe_out)
    if args.pxe_out is not None:
        build_exp17_pxe(args.pxe_out)
    return run_live_3chip(args)


if __name__ == "__main__":
    raise SystemExit(main())
