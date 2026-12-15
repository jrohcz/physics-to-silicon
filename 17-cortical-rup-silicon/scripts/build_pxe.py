#!/usr/bin/env python3
"""
Cross-compile Experiment 17 Zero-OS Bare-Metal PXE kernel (exp17_cortical_rup.pxe)
using 15-zero-os-x86-datacenter/scripts/build_x64_avx.py + boot64_avx.s.
"""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
EXP17_DIR = SCRIPT_DIR.parent
REPO_ROOT = EXP17_DIR.parent

BUILDER = REPO_ROOT / "15-zero-os-x86-datacenter" / "scripts" / "build_x64_avx.py"
PAYLOAD_C = EXP17_DIR / "payloads" / "zero_os_cortical_rup.c"


def build_exp17_pxe(out_path: Path | None = None) -> Path:
    if out_path is None:
        out_path = Path("/tmp/exp17_build/exp17_cortical_rup.pxe")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, str(BUILDER), str(PAYLOAD_C), str(out_path)],
        check=True,
    )
    return out_path


def main() -> int:
    target = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else None
    pxe = build_exp17_pxe(target)
    sz = pxe.stat().st_size
    print(f"[PXE] Ready: {pxe} ({sz} bytes = {sz / 1024:.2f} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
