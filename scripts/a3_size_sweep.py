#!/usr/bin/env python3
"""
a3_size_sweep.py — COL334 A1, Part A3.2 "Make transmission delay visible"

Default mode: pings T1 and T3 at sizes 64/256/512/1024/1400 bytes (30
pings each), takes the min RTT per size, and fits a line (slope/intercept)
per target.

    python scripts/a3_size_sweep.py --t1 10.184.0.1

--find-pmtu mode: if the default sweep shows a target going silent at
1400 bytes with no ping-level explanation, this pins down why. Binary
searches with the Don't-Fragment bit set to find the largest packet that
actually gets through, then classifies what happens just above that size:
    SUCCESS    — reply came back normally
    FRAG_NEEDED — router explicitly said "too big, and DF means I can't
                  split it" (a clean MTU boundary, path MTU discovery
                  working as designed)
    BLACKHOLE  — no reply, no explicit ICMP feedback either (packets
                  just vanish — either the FRAG_NEEDED message itself is
                  being filtered somewhere on the return path, or this
                  is unrelated rate-limiting of large ICMP, not a real
                  MTU limit at all)
That distinction is the actual finding — write it up, don't just report
a threshold number.

    python scripts/a3_size_sweep.py --t1 10.184.0.1 --find-pmtu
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
SIZES = [64, 256, 512, 1024, 1400]


def ping(target, size, count=30, timeout=60):
    cmd = (["ping", "-n", str(count), "-l", str(size), target] if WIN
           else ["ping", "-c", str(count), "-s", str(size), target])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return " ".join(cmd), out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        return " ".join(cmd), "!! timed out"


def parse_min_rtt(raw_text):
    rtts = [float(m) for m in re.findall(r"time[=<]([\d.]+)\s*ms", raw_text)]
    return min(rtts) if rtts else None


def linfit(xs, ys):
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den = sum((x - mean_x) ** 2 for x in xs)
    slope = num / den if den else 0
    intercept = mean_y - slope * mean_x
    return slope, intercept


def probe_df(host, size, count=3, timeout=10):
    """One DF-set probe at `size` bytes payload. Returns (outcome, cmdline, raw_text)."""
    cmd = (["ping", "-n", str(count), "-f", "-l", str(size), host] if WIN
           else ["ping", "-c", str(count), "-M", "do", "-s", str(size), host])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        text = out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        text = "!! timed out"
    except FileNotFoundError:
        text = f"!! {cmd[0]} not found"

    if "Reply from" in text or "bytes from" in text:
        outcome = "SUCCESS"
    elif ("fragmented but DF set" in text or "Frag needed" in text
          or "Message too long" in text or "frag needed" in text.lower()):
        outcome = "FRAG_NEEDED"
    else:
        outcome = "BLACKHOLE"
    return outcome, " ".join(cmd), text


def find_pmtu(host, low=64, high=1472):
    """Binary search for the largest payload size that gets a reply with
    DF set. Returns (last_good_size, boundary_outcome, log) where log is
    a list of (size, outcome, cmdline, raw_text) for every probe made."""
    log = []
    lo, hi = low, high
    last_good = None
    boundary_outcome = None
    while lo <= hi:
        mid = (lo + hi) // 2
        outcome, cmdline, text = probe_df(host, mid)
        log.append((mid, outcome, cmdline, text))
        if outcome == "SUCCESS":
            last_good = mid
            lo = mid + 1
        else:
            boundary_outcome = outcome
            hi = mid - 1
    return last_good, boundary_outcome, log


def run_pmtu_mode(targets):
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_path = RAW / f"a3_pmtu_{stamp}.txt"

    lines = [identity_stamp(), "=" * 70, ""]
    lines.append("A3.2 supplementary experiment — path MTU discovery with the "
                 "Don't-Fragment bit set. Not one of the handout's default "
                 "commands; run alongside the standard size sweep to explain "
                 "a size where ping went silent (per Piazza: additional "
                 "commands are fine as long as the default ones are also "
                 "shown and documented).")
    lines.append("")

    summary_lines = []
    for tag, host in targets.items():
        print(f"binary-searching PMTU to {tag} ({host}) ...")
        last_good, boundary, log = find_pmtu(host)
        lines.append(f"--- {tag} ({host}) ---")
        for size, outcome, cmdline, text in log:
            lines.append(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] $ {cmdline}  -> {outcome}")
            lines.append(text.strip())
            lines.append("-" * 70)
        if last_good is not None:
            total = last_good + 28  # + 8-byte ICMP header + 20-byte IPv4 header
            verdict = {
                "FRAG_NEEDED": ("Clean MTU boundary: the network explicitly told us "
                                "the packet was too big and DF meant it couldn't split "
                                "it. Path MTU discovery is working as designed here."),
                "BLACKHOLE": ("Silent blackhole: packets above this size just vanish, "
                              "with no ICMP feedback at all. Either the 'fragmentation "
                              "needed' message is being dropped somewhere on the return "
                              "path, or this is unrelated large-ICMP rate-limiting, not "
                              "a real MTU limit. Can't fully distinguish those two from "
                              "ping alone."),
                None: "Every size in the search range succeeded — no boundary found in [64, 1472].",
            }[boundary]
            summary = (f"{tag} ({host}): largest working payload = {last_good} bytes "
                       f"(~{total} bytes on the wire). Just above that: {boundary or 'n/a'}. {verdict}")
        else:
            summary = f"{tag} ({host}): even 64 bytes failed with DF set — check connectivity."
        lines.append(summary)
        lines.append("")
        summary_lines.append(summary)

    out_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"\nFull probe log: {out_path}")
    print("\nSummary:")
    for s in summary_lines:
        print(f"  {s}")
    print("\nLog this file as A4 evidence — it's the 'measurement that would "
          "prove it' for an A5 finding about the T3 1400-byte blackout.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t1", required=True)
    ap.add_argument("--find-pmtu", action="store_true",
                     help="binary-search path MTU with DF set instead of the standard sweep")
    args = ap.parse_args()

    targets = {"T1": args.t1, "T3": TARGETS["T3"]}

    if args.find_pmtu:
        run_pmtu_mode(targets)
        return

    stamp = time.strftime("%Y%m%d_%H%M%S")
    raw_path = RAW / f"a3_size_sweep_{stamp}.txt"
    csv_path = PROCESSED / f"a3_size_sweep_{stamp}.csv"

    rows = []
    with open(raw_path, "w", encoding="utf-8") as rawf:
        rawf.write(identity_stamp() + "\n" + "=" * 70 + "\n\n")
        for tag, host in targets.items():
            for size in SIZES:
                print(f"pinging {tag} ({host}) at {size} bytes ...")
                cmdline, raw_out = ping(host, size)
                rawf.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] $ {cmdline}\n{raw_out}\n{'-'*70}\n\n")
                min_rtt = parse_min_rtt(raw_out)
                rows.append((tag, host, size, min_rtt))

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["target", "host", "size_bytes", "min_rtt_ms"])
        w.writerows(rows)

    print(f"\nRaw (evidence): {raw_path}")
    print(f"Summary: {csv_path}")

    for tag in targets:
        xs = [r[2] for r in rows if r[0] == tag and r[3] is not None]
        ys = [r[3] for r in rows if r[0] == tag and r[3] is not None]
        if len(xs) >= 2:
            slope, intercept = linfit(xs, ys)
            print(f"  {tag}: slope={slope:.5f} ms/byte  intercept={intercept:.3f} ms")


if __name__ == "__main__":
    main()