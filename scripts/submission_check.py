#!/usr/bin/env python3
"""
submission_check.py — pre-flight check against the handout's "before you
upload" list. Run this before you zip anything, on the unzipped folder.

Checks:
    - Part A PDF name matches exactly, <= 20 pages
    - captures/ has exactly 12 .pcapng, correctly named per teammate
    - logs/ has exactly 12 .log, correctly named (netlab_gen's own format)
    - no stray files (.DS_Store, __MACOSX, nested extra folders)
    - capinfos sanity check that a pcapng wasn't re-saved by Wireshark
      (heuristic only — dumpcap/tshark's own writer leaves different
      metadata than Wireshark's File->Save As tends to. NOT a substitute
      for just never re-saving; verify by eye if this flags something.)

Usage:
    python scripts/submission_check.py --parta path/to/A1_..._partA.pdf
    python scripts/submission_check.py --partb-dir path/to/unzipped_partB_folder
    python scripts/submission_check.py --parta ... --partb-dir ...
"""
import argparse
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import ROLL_1, ROLL_2, PARTA_PDF, PARTB_ZIP

CAPTURE_RE = re.compile(rf"^({ROLL_1}|{ROLL_2})_D[12]_W[123]\.pcapng$")
LOG_RE = re.compile(rf"^netlab_gen_({ROLL_1}|{ROLL_2})_D[12]_W[123]\.log$")


def check_parta(pdf_path: pathlib.Path) -> bool:
    print(f"--- Part A: {pdf_path.name} ---")
    ok = True
    if pdf_path.name != PARTA_PDF:
        print(f"  FAIL name: expected '{PARTA_PDF}', got '{pdf_path.name}'")
        ok = False
    try:
        out = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True)
        m = re.search(r"Pages:\s+(\d+)", out.stdout)
        if m:
            pages = int(m.group(1))
            print(f"  pages: {pages}")
            if pages > 20:
                print("  FAIL: exceeds 20-page limit")
                ok = False
    except FileNotFoundError:
        print("  (pdfinfo not found — page count not checked, verify by hand)")
    print("  OK" if ok else "  ISSUES ABOVE")
    return ok


def check_partb(root: pathlib.Path) -> bool:
    print(f"--- Part B: {root} ---")
    ok = True

    if not (root / "report.pdf").exists():
        print("  FAIL: report.pdf missing at root")
        ok = False

    for extra in root.rglob("*"):
        if extra.name == ".DS_Store" or "__MACOSX" in extra.parts:
            print(f"  FAIL: stray file {extra}")
            ok = False

    captures_dir = root / "captures"
    logs_dir = root / "logs"

    caps = sorted(p.name for p in captures_dir.glob("*.pcapng")) if captures_dir.exists() else []
    logs = sorted(p.name for p in logs_dir.glob("*.log")) if logs_dir.exists() else []

    if len(caps) != 12:
        print(f"  FAIL: expected 12 .pcapng, found {len(caps)}")
        ok = False
    for c in caps:
        if not CAPTURE_RE.match(c):
            print(f"  FAIL: bad capture filename '{c}'")
            ok = False

    if len(logs) != 12:
        print(f"  FAIL: expected 12 .log, found {len(logs)}")
        ok = False
    for l in logs:
        if not LOG_RE.match(l):
            print(f"  FAIL: bad log filename '{l}'")
            ok = False

    cap_keys = {c.replace(".pcapng", "") for c in caps}
    log_keys = {l.replace("netlab_gen_", "").replace(".log", "") for l in logs}
    missing = cap_keys - log_keys
    if missing:
        print(f"  WARN: captures with no matching log: {sorted(missing)}")

    if captures_dir.exists():
        for c in caps:
            cp = captures_dir / c
            try:
                info = subprocess.run(["capinfos", str(cp)], capture_output=True, text=True)
            except FileNotFoundError:
                print("  (capinfos not found — re-save check skipped, install Wireshark CLI tools)")
                break
            if "Wireshark" in info.stdout and "dumpcap" not in info.stdout.lower():
                print(f"  WARN: {c} — capinfos suggests it may have been re-saved "
                      f"by Wireshark rather than written directly by dumpcap/tshark. "
                      f"Verify by eye.")

    print("  OK" if ok else "  ISSUES ABOVE")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parta", type=pathlib.Path)
    ap.add_argument("--partb-dir", type=pathlib.Path)
    args = ap.parse_args()

    if not args.parta and not args.partb_dir:
        sys.exit("pass --parta and/or --partb-dir")

    all_ok = True
    if args.parta:
        all_ok &= check_parta(args.parta)
    if args.partb_dir:
        all_ok &= check_partb(args.partb_dir)

    print(f"\nExpected ZIP layout:\n{PARTB_ZIP}")
    print("├── report.pdf")
    print("├── captures/   12 .pcapng — 6 per teammate")
    print("├── logs/       12 .log")
    print("└── analysis/   scripts")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
