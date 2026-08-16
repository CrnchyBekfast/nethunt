#!/usr/bin/env python3
"""
a3_ping_sweep.py — COL334 A1, Part A3.1 "Where does the time go?"

Pings T1-T5, 50 packets each, parses min/median/max RTT, writes evidence-
grade raw output and a summary CSV ready for a3_plot_all.py.

T1 (gateway) must be supplied — look it up first with a1_local_snapshot.py.

Usage:
    python scripts/a3_ping_sweep.py --t1 10.24.3.1
"""
import argparse
import csv
import pathlib
import platform
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import TARGETS, RAW, PROCESSED, identity_stamp

WIN = platform.system().lower().startswith("win")


def ping(target, count=50, timeout=90):
    cmd = (["ping", "-n", str(count), target] if WIN
           else ["ping", "-c", str(count), target])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return " ".join(cmd), out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        return " ".join(cmd), "!! timed out"


def parse_rtts(raw_text):
    return [float(m) for m in re.findall(r"time[=<]([\d.]+)\s*ms", raw_text)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t1", required=True, help="gateway IP, from a1_local_snapshot.py")
    ap.add_argument("--count", type=int, default=50)
    args = ap.parse_args()

    targets = dict(TARGETS)
    targets["T1"] = args.t1

    stamp = time.strftime("%Y%m%d_%H%M%S")
    raw_path = RAW / f"a3_ping_sweep_{stamp}.txt"
    csv_path = PROCESSED / f"a3_ping_sweep_{stamp}.csv"

    rows = []
    with open(raw_path, "w", encoding="utf-8") as rawf:
        rawf.write(identity_stamp() + "\n" + "=" * 70 + "\n\n")
        for tag, host in targets.items():
            print(f"pinging {tag} ({host}) x{args.count} ...")
            cmdline, raw_out = ping(host, args.count)
            rawf.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] $ {cmdline}\n{raw_out}\n{'-'*70}\n\n")
            rtts = parse_rtts(raw_out)
            if rtts:
                rows.append((tag, host, len(rtts), min(rtts),
                             statistics.median(rtts), max(rtts)))
            else:
                rows.append((tag, host, 0, "", "", ""))

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["target", "host", "n_replies", "min_ms", "median_ms", "max_ms"])
        w.writerows(rows)

    print(f"\nRaw (evidence): {raw_path}")
    print(f"Summary: {csv_path}")
    for r in rows:
        print(f"  {r[0]:>3} {r[1]:<20} n={r[2]:<3} min={r[3]} median={r[4]} max={r[5]}")


if __name__ == "__main__":
    main()
