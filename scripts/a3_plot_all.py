#!/usr/bin/env python3
"""
a3_plot_all.py — COL334 A1, Part A3, all three plots.

Reads the latest CSVs produced by a3_ping_sweep.py, a3_size_sweep.py, and
a3_continuous_ping.py and produces:
    a3_1_rtt_vs_distance.png
    a3_2_rtt_vs_size.png
    a3_3_rtt_vs_time.png

Fill in config.APPROX_DISTANCE_KM (T1/T2/T3) before running the first plot.

Usage:
    python scripts/a3_plot_all.py
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import PROCESSED, APPROX_DISTANCE_KM

try:
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("Missing dep — run: pip install -r requirements.txt")


def latest(pattern):
    matches = sorted(PROCESSED.glob(pattern))
    return matches[-1] if matches else None


def plot_a31():
    path = latest("a3_ping_sweep_*.csv")
    if not path:
        print("No a3_ping_sweep CSV found — skipping A3.1 plot.")
        return
    xs, ys, labels = [], [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            dist = APPROX_DISTANCE_KM.get(row["target"])
            if dist is None or not row["min_ms"]:
                continue
            xs.append(dist)
            ys.append(float(row["min_ms"]))
            labels.append(row["target"])
    if not xs:
        print("A3.1: no usable rows — fill in APPROX_DISTANCE_KM in config.py first.")
        return
    plt.figure()
    plt.scatter(xs, ys)
    for x, y, l in zip(xs, ys, labels):
        plt.annotate(l, (x, y))
    plt.xlabel("Approx. distance (km)")
    plt.ylabel("Min RTT (ms)")
    plt.title("A3.1 — RTT floor vs distance")
    out = PROCESSED / "a3_1_rtt_vs_distance.png"
    plt.savefig(out, dpi=150)
    print(f"Saved {out}")


def plot_a32():
    path = latest("a3_size_sweep_*.csv")
    if not path:
        print("No a3_size_sweep CSV found — skipping A3.2 plot.")
        return
    by_target = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if not row["min_rtt_ms"]:
                continue
            by_target.setdefault(row["target"], []).append(
                (int(row["size_bytes"]), float(row["min_rtt_ms"]))
            )
    plt.figure()
    for tag, pts in by_target.items():
        pts.sort()
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        plt.plot(xs, ys, "o-", label=tag)
    plt.xlabel("Packet size (bytes)")
    plt.ylabel("Min RTT (ms)")
    plt.title("A3.2 — transmission delay")
    plt.legend()
    out = PROCESSED / "a3_2_rtt_vs_size.png"
    plt.savefig(out, dpi=150)
    print(f"Saved {out}  (a3_size_sweep.py already prints slope/intercept per "
          "target — quote those numbers in your report)")


def plot_a33():
    busy = latest("a3_continuous_busy_*.csv")
    quiet = latest("a3_continuous_quiet_*.csv")
    if not busy and not quiet:
        print("No a3_continuous CSVs found — skipping A3.3 plot.")
        return
    plt.figure()
    for path, label in [(busy, "busy"), (quiet, "quiet")]:
        if not path:
            continue
        xs, ys = [], []
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                xs.append(int(row["t_seconds_from_start"]))
                ys.append(float(row["rtt_ms"]))
        plt.plot(xs, ys, label=label, linewidth=0.8)
    plt.xlabel("Time (approx. seconds)")
    plt.ylabel("RTT (ms)")
    plt.title("A3.3 — RTT to T3 over time")
    plt.legend()
    out = PROCESSED / "a3_3_rtt_vs_time.png"
    plt.savefig(out, dpi=150)
    print(f"Saved {out}")


if __name__ == "__main__":
    plot_a31()
    plot_a32()
    plot_a33()
