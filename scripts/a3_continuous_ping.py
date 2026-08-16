#!/usr/bin/env python3
"""
a3_continuous_ping.py — COL334 A1, Part A3.3 "Watch a queue fill"

Pings T3 continuously for N seconds (default 300 = 5 min), logging RTT to
CSV in send order. Run once at a busy hour, once at a quiet hour — the
--label tags each run so a3_plot_all.py puts them on the same axes.

Usage:
    python scripts/a3_continuous_ping.py --label busy
    python scripts/a3_continuous_ping.py --label quiet
"""
import argparse
import csv
import pathlib
import platform
import re
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import TARGETS, RAW, PROCESSED, identity_stamp

WIN = platform.system().lower().startswith("win")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, choices=["busy", "quiet"])
    ap.add_argument("--seconds", type=int, default=300)
    ap.add_argument("--target", default=TARGETS["T3"])
    args = ap.parse_args()

    count = max(1, args.seconds)  # ~1 ping/sec
    cmd = (["ping", "-n", str(count), args.target] if WIN
           else ["ping", "-c", str(count), "-i", "1", args.target])

    print(f"Pinging {args.target} for ~{args.seconds}s (label={args.label}) ...")
    stamp = time.strftime("%Y%m%d_%H%M%S")
    raw_path = RAW / f"a3_continuous_{args.label}_{stamp}.txt"
    csv_path = PROCESSED / f"a3_continuous_{args.label}_{stamp}.csv"

    out = subprocess.run(cmd, capture_output=True, text=True, timeout=args.seconds + 60)
    raw_path.write_text(
        f"{identity_stamp()}\n{'=' * 70}\n\n$ {' '.join(cmd)}\n\n{out.stdout}\n{out.stderr}",
        encoding="utf-8"
    )

    rtts = [float(m) for m in re.findall(r"time[=<]([\d.]+)\s*ms", out.stdout)]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_seconds_from_start", "rtt_ms"])
        for i, rtt in enumerate(rtts):
            w.writerow([i, rtt])

    print(f"Raw (evidence): {raw_path}")
    print(f"Timeseries: {csv_path}  ({len(rtts)} samples)")
    print("Note: t_seconds_from_start is the reply's send index, not a real "
          "packet timestamp — ping doesn't expose per-line timestamps by "
          "default. Good enough at ~1 pkt/sec for A3.3's shape question; "
          "add -D (Linux) if you want wall-clock timestamps per line instead.")


if __name__ == "__main__":
    main()
