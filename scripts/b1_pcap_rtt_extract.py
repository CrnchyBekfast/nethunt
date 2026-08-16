#!/usr/bin/env python3
"""
b1_pcap_rtt_extract.py — COL334 A1, Part B1 "Two Days, Two Devices" (PL1/PL2)

Extracts ICMP RTTs to T1 and T3 from each of your 12 capture files, and
computes median/p95 per window — the numbers PL1 (per-window line) and
PL2 (grouped bars by band) plot directly.

Requires tshark on PATH (ships with Wireshark, which the assignment already
requires you to install for Part B).

Naming assumption: captures live in data/captures/, named exactly
<ROLL>_D<d>_W<w>.pcapng, per the handout.

Usage:
    python scripts/b1_pcap_rtt_extract.py --roll 2024AM10227 --t1 10.24.3.1
"""
import argparse
import csv
import pathlib
import statistics
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import CAPTURES, PROCESSED, TARGETS


def tshark_rtts(pcap_path, host):
    """Pulls ICMP echo RTTs to `host` from a capture via tshark's
    icmp.resptime field (seconds, matched request->reply automatically)."""
    cmd = [
        "tshark", "-r", str(pcap_path),
        "-Y", f"icmp && ip.addr == {host} && icmp.resptime",
        "-T", "fields", "-e", "icmp.resptime",
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        sys.exit("tshark not found — install Wireshark / add it to PATH")
    vals = []
    for line in out.stdout.splitlines():
        line = line.strip()
        if line:
            try:
                vals.append(float(line) * 1000)  # seconds -> ms
            except ValueError:
                pass
    return vals


def p95(vals):
    if not vals:
        return None
    s = sorted(vals)
    idx = int(round(0.95 * (len(s) - 1)))
    return s[idx]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roll", required=True)
    ap.add_argument("--t1", required=True, help="your gateway IP for this device/network")
    args = ap.parse_args()

    rows = []
    for day in (1, 2):
        for window in (1, 2, 3):
            pcap = CAPTURES / f"{args.roll}_D{day}_W{window}.pcapng"
            if not pcap.exists():
                print(f"  (missing) {pcap.name}")
                continue
            for tag, host in (("T1", args.t1), ("T3", TARGETS["T3"])):
                rtts = tshark_rtts(pcap, host)
                if rtts:
                    rows.append((args.roll, f"D{day}W{window}", tag,
                                 round(statistics.median(rtts), 2),
                                 round(p95(rtts), 2), len(rtts)))
                else:
                    rows.append((args.roll, f"D{day}W{window}", tag, "", "", 0))

    out_csv = PROCESSED / f"b1_rtt_{args.roll}.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["roll", "window", "target", "median_rtt_ms", "p95_rtt_ms", "n_samples"])
        w.writerows(rows)

    print(f"Saved {out_csv}")
    print("Run this once per teammate (each on their own 6 captures), then "
          "combine both CSVs for PL1 (one line per teammate across all 6 "
          "windows) and PL2 (grouped bars per teammate by W1/W2/W3, both days).")


if __name__ == "__main__":
    main()
