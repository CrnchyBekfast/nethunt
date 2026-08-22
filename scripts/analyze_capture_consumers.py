#!/usr/bin/env python3
"""
analyze_capture_consumers.py — COL334 Assignment 1, B1 Q2

For each .pcapng capture, runs tshark's protocol-hierarchy and
conversation statistics, then reports:
  - total capture size
  - the top protocols by bytes
  - the top conversations by bytes (TCP and UDP)

This automates the per-window "biggest non-workload byte consumer"
analysis for B1's Q2, which was originally done by running the two
tshark commands manually against each of the six captures.

Usage:
    python3 analyze_capture_consumers.py <capture.pcapng> [more.pcapng ...]

Example:
    python3 analyze_capture_consumers.py captures/*.pcapng

Requires tshark (bundled with Wireshark). On macOS the binary usually
lives at /Applications/Wireshark.app/Contents/MacOS/tshark — set the
TSHARK environment variable if it is somewhere else:

    TSHARK=/opt/homebrew/bin/tshark python3 analyze_capture_consumers.py ...
"""

import os
import re
import subprocess
import sys

DEFAULT_TSHARK_PATHS = [
    "/Applications/Wireshark.app/Contents/MacOS/tshark",
    "/usr/bin/tshark",
    "/usr/local/bin/tshark",
    "/opt/homebrew/bin/tshark",
]


def find_tshark():
    env = os.environ.get("TSHARK")
    if env and os.path.exists(env):
        return env
    for path in DEFAULT_TSHARK_PATHS:
        if os.path.exists(path):
            return path
    # fall back to PATH lookup
    return "tshark"


TSHARK = find_tshark()


def run_tshark(args):
    try:
        result = subprocess.run(
            [TSHARK] + args,
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout
    except FileNotFoundError:
        print(f"ERROR: tshark not found at '{TSHARK}'.")
        print("Set the TSHARK environment variable to its full path.")
        sys.exit(1)


def protocol_hierarchy(path):
    """Return (total_bytes, [(protocol, bytes), ...]) sorted by bytes desc."""
    out = run_tshark(["-r", path, "-q", "-z", "io,phs"])
    total = None
    entries = []
    for line in out.splitlines():
        m = re.match(r"^(\s*)(\S+)\s+frames:(\d+)\s+bytes:(\d+)", line)
        if not m:
            continue
        indent, proto, frames, byts = m.groups()
        byts = int(byts)
        if proto == "frame" and total is None:
            total = byts
            continue
        entries.append((proto, byts, len(indent)))
    entries.sort(key=lambda e: -e[1])
    return total, entries


def top_conversations(path, kind, limit=6):
    """kind is 'tcp' or 'udp'. Returns the top N raw table lines."""
    out = run_tshark(["-r", path, "-q", "-z", f"conv,{kind}"])
    lines = out.splitlines()
    # data rows sit after the header block; keep lines that look like
    # "<addr>:<port> <-> <addr>:<port>  <numbers...>"
    rows = [ln for ln in lines if "<->" in ln]
    return rows[:limit]


def human(n):
    for unit in ["B", "kB", "MB", "GB"]:
        if abs(n) < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def analyze(path):
    name = os.path.basename(path)
    print("=" * 70)
    print(f"CAPTURE: {name}")
    print("=" * 70)

    total, entries = protocol_hierarchy(path)
    if total is None:
        print("  Could not read capture (is the path correct?)")
        return

    print(f"Total capture size: {total:,} bytes ({human(total)})")
    print()
    print("Top protocols by bytes:")
    seen = set()
    shown = 0
    for proto, byts, depth in entries:
        if proto in seen:
            continue
        seen.add(proto)
        pct = 100.0 * byts / total
        print(f"  {proto:<16} {byts:>14,} bytes  ({pct:5.1f}%)")
        shown += 1
        if shown >= 8:
            break

    for kind in ("tcp", "udp"):
        rows = top_conversations(path, kind)
        if rows:
            print()
            print(f"Top {kind.upper()} conversations by bytes:")
            for r in rows:
                print("  " + r.strip())

    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 analyze_capture_consumers.py <capture.pcapng> [...]")
        sys.exit(1)
    for path in sys.argv[1:]:
        analyze(path)
