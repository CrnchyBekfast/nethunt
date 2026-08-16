#!/usr/bin/env python3
"""
a2_hop_aggregate.py — COL334 A1, Part A2.1

Reads one or more parsed traceroute CSVs (from a2_traceroute_batch.py) and
builds the aggregated hop table the handout asks for: for every distinct
internal hop, which traces it appears in, its position in each, RTT stats,
and a *suggested* role. The suggestion is a heuristic based on how often a
hop shows up and how fast it answers — it is not the answer. The handout
wants your reasoning about why a hop sits where it does; this just stops
you from cross-referencing 15 raw traceroutes by hand.

Usage:
    python scripts/a2_hop_aggregate.py
    # or point it at specific files:
    python scripts/a2_hop_aggregate.py data/processed/a2_traceroute_hops_*.csv
"""
import argparse
import csv
import glob
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import PROCESSED, is_internal_hop


def guess_role(rtts, n_traces_total, n_traces_seen):
    avg_rtt = sum(rtts) / len(rtts) if rtts else None
    frac_seen = n_traces_seen / n_traces_total if n_traces_total else 0
    if frac_seen > 0.8 and avg_rtt is not None and avg_rtt < 5:
        return "candidate: campus core / near your gateway"
    if frac_seen > 0.8:
        return "candidate: shared upstream hop (seen in almost every trace)"
    if frac_seen < 0.25:
        return "candidate: destination-specific / edge hop"
    return "candidate: mid-path — inspect manually"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", help="parsed traceroute CSV(s) or glob(s)")
    ap.add_argument("--include-external", action="store_true",
                     help="also include public-internet hops (default: internal-only, "
                          "per the handout's 'internal topology graph' wording)")
    args = ap.parse_args()

    paths = []
    for arg in args.paths:
        paths.extend(glob.glob(arg))
    if not paths:
        paths = [str(p) for p in PROCESSED.glob("a2_traceroute_hops_*.csv")]
    if not paths:
        print("No parsed traceroute CSVs found. Run a2_traceroute_batch.py first.")
        return

    by_hop = defaultdict(lambda: {"traces": set(), "positions": [], "rtts": []})
    all_dests = set()
    n_excluded = 0

    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                dest = row["destination"]
                all_dests.add(dest)
                ip = row["hop_ip"]
                if ip in ("UNRESPONSIVE", "") or ip.startswith("UNPARSED:"):
                    continue
                if not args.include_external and not is_internal_hop(ip):
                    n_excluded += 1
                    continue
                by_hop[ip]["traces"].add(dest)
                by_hop[ip]["positions"].append(f"{dest}:{row['hop_pos']}")
                try:
                    by_hop[ip]["rtts"].append(float(row["rtt_ms"]))
                except ValueError:
                    pass

    out_path = PROCESSED / "a2_hop_table.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hop_ip", "appears_in_traces", "positions", "rtt_min",
                     "rtt_avg", "rtt_max", "suggested_role"])
        for ip, d in sorted(by_hop.items(), key=lambda kv: -len(kv[1]["traces"])):
            traces = sorted(d["traces"])
            rtts = d["rtts"]
            role = guess_role(rtts, len(all_dests), len(traces))
            w.writerow([
                ip, "; ".join(traces), "; ".join(d["positions"]),
                min(rtts) if rtts else "",
                round(sum(rtts) / len(rtts), 2) if rtts else "",
                max(rtts) if rtts else "",
                role,
            ])

    print(f"Aggregated hop table: {out_path}")
    print(f"{len(by_hop)} distinct internal hops across {len(all_dests)} destinations.")
    if n_excluded and not args.include_external:
        print(f"Excluded {n_excluded} public-internet hop entries "
              "(pass --include-external to keep them).")
    print("The 'suggested_role' column is a heuristic, not an answer.")


if __name__ == "__main__":
    main()