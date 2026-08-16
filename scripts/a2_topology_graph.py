#!/usr/bin/env python3
"""
a2_topology_graph.py — COL334 A1, Part A2.1

Builds the internal topology graph (routers as nodes, observed adjacency as
edges) from the parsed traceroute CSVs, and renders it to PNG. Internal-only
by default, per the handout: "build the internal topology graph." Pass
--include-external if you want the full path out to the destination too
(useful for A1's diagram, not what A2.1 is asking for).

Requires: networkx, matplotlib (pip install -r requirements.txt)

Usage:
    python scripts/a2_topology_graph.py
    python scripts/a2_topology_graph.py data/processed/a2_traceroute_hops_*.csv
    python scripts/a2_topology_graph.py --include-external
"""
import argparse
import csv
import glob
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import PROCESSED, is_internal_hop

try:
    import networkx as nx
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("Missing deps — run: pip install -r requirements.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", help="parsed traceroute CSV(s) or glob(s)")
    ap.add_argument("--include-external", action="store_true",
                     help="also include public-internet hops (default: internal-only)")
    args = ap.parse_args()

    paths = []
    for arg in args.paths:
        paths.extend(glob.glob(arg))
    if not paths:
        paths = [str(p) for p in PROCESSED.glob("a2_traceroute_hops_*.csv")]
    if not paths:
        print("No parsed traceroute CSVs found. Run a2_traceroute_batch.py first.")
        return

    by_dest = defaultdict(list)
    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                by_dest[row["destination"]].append(
                    (int(row["hop_pos"]), row["hop_ip"])
                )

    G = nx.DiGraph()
    n_excluded = 0
    for dest, hops in by_dest.items():
        hops.sort()
        chain = []
        for _, ip in hops:
            if ip in ("UNRESPONSIVE", "") or ip.startswith("UNPARSED:"):
                continue
            if not args.include_external and not is_internal_hop(ip):
                n_excluded += 1
                continue
            chain.append(ip)
        for a, b in zip(chain, chain[1:]):
            if G.has_edge(a, b):
                G[a][b]["weight"] += 1
                G[a][b]["dests"].add(dest)
            else:
                G.add_edge(a, b, weight=1, dests={dest})

    out_csv = PROCESSED / "a2_topology_edges.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["from_ip", "to_ip", "seen_in_n_traces", "dests"])
        for a, b, d in G.edges(data=True):
            w.writerow([a, b, d["weight"], "; ".join(sorted(d["dests"]))])

    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(G, seed=42, k=0.9)
    weights = [G[a][b]["weight"] for a, b in G.edges()]
    nx.draw(G, pos, with_labels=True, node_size=500, font_size=7,
            node_color="#cfe3ff", edge_color="#888",
            width=[1 + w * 0.4 for w in weights], arrows=True, arrowsize=10)
    title = "Observed internal topology (edge width = # traces sharing that hop)"
    if args.include_external:
        title = "Observed topology, INCLUDING external hops (not what A2.1 asks for)"
    plt.title(title)
    out_png = PROCESSED / "a2_topology_graph.png"
    plt.tight_layout()
    plt.savefig(out_png, dpi=150)

    print(f"Edge list: {out_csv}")
    print(f"Graph image: {out_png}")
    if n_excluded and not args.include_external:
        print(f"Excluded {n_excluded} public-internet hop entries "
              "(pass --include-external to keep them).")
    print("Layout is force-directed, NOT geographic — relabel/rearrange by "
          "hand in your report if the auto-layout doesn't read clearly.")


if __name__ == "__main__":
    main()