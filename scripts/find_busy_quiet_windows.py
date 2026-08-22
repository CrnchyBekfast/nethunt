#!/usr/bin/env python3
"""
A3.3 helper — find the busiest and quietest 5-minute windows
from a long timestamped ping capture.

Usage:
    python3 find_busy_quiet_windows.py ping_overnight.txt

Expects each line in the format:
    2026-08-21 18:03:45 64 bytes from 8.8.8.8: icmp_seq=12 ttl=112 time=45.123 ms

Outputs:
    - The 5-minute window with the highest mean RTT ("busy")
    - The 5-minute window with the lowest mean RTT ("quiet")
    - Also reports based on RTT variance, in case that diverges from mean
    - Writes both windows out as separate CSV files ready for plotting
"""

import re
import sys
import csv
from datetime import datetime, timedelta
import statistics

LINE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+.*time=([\d.]+)\s*ms"
)

def parse_file(path):
    points = []
    with open(path, "r") as f:
        for line in f:
            m = LINE_RE.match(line)
            if m:
                ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
                rtt = float(m.group(2))
                points.append((ts, rtt))
    return points

def sliding_windows(points, window_minutes=5):
    """Yield (start_time, end_time, list_of_rtts) for every possible
    window_minutes-wide window, stepping one data point at a time."""
    window = timedelta(minutes=window_minutes)
    n = len(points)
    start_idx = 0
    for end_idx in range(n):
        end_ts = points[end_idx][0]
        # advance start_idx until window is <= window_minutes wide
        while points[end_idx][0] - points[start_idx][0] > window:
            start_idx += 1
        if points[end_idx][0] - points[start_idx][0] >= window - timedelta(seconds=30):
            # only consider "full" windows (close to 5 min of data)
            rtts = [p[1] for p in points[start_idx:end_idx + 1]]
            if len(rtts) >= 30:  # at least ~30 samples for a meaningful 5-min window
                yield points[start_idx][0], points[end_idx][0], rtts

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 find_busy_quiet_windows.py <ping_log_file>")
        sys.exit(1)

    path = sys.argv[1]
    points = parse_file(path)
    print(f"Parsed {len(points)} timestamped RTT samples from {path}")

    if len(points) < 300:
        print("Warning: fewer than 300 samples found — check the timestamp regex "
              "matches your file's actual format, or the capture is too short.")

    best_busy = None   # (mean_rtt, start, end, rtts)
    best_quiet = None  # (mean_rtt, start, end, rtts)
    best_busy_var = None
    best_quiet_var = None

    for start, end, rtts in sliding_windows(points, window_minutes=5):
        mean_rtt = statistics.mean(rtts)
        var_rtt = statistics.variance(rtts) if len(rtts) > 1 else 0

        if best_busy is None or mean_rtt > best_busy[0]:
            best_busy = (mean_rtt, start, end, rtts)
        if best_quiet is None or mean_rtt < best_quiet[0]:
            best_quiet = (mean_rtt, start, end, rtts)

        if best_busy_var is None or var_rtt > best_busy_var[0]:
            best_busy_var = (var_rtt, start, end, rtts)
        if best_quiet_var is None or var_rtt < best_quiet_var[0]:
            best_quiet_var = (var_rtt, start, end, rtts)

    if best_busy is None:
        span = (points[-1][0] - points[0][0]) if points else None
        print("\nNo complete 5-minute window found yet.")
        if span:
            print(f"Capture currently spans only {span} — need at least 5 minutes "
                  f"of continuous data with 30+ samples in that span.")
        print("Let the capture run longer, then re-run this script.")
        sys.exit(0)

    print("\n=== Busiest window (highest mean RTT) ===")
    print(f"Start: {best_busy[1]}  End: {best_busy[2]}")
    print(f"Mean RTT: {best_busy[0]:.2f} ms  (n={len(best_busy[3])})")

    print("\n=== Quietest window (lowest mean RTT) ===")
    print(f"Start: {best_quiet[1]}  End: {best_quiet[2]}")
    print(f"Mean RTT: {best_quiet[0]:.2f} ms  (n={len(best_quiet[3])})")

    print("\n=== Busiest window (highest RTT variance — spikiness) ===")
    print(f"Start: {best_busy_var[1]}  End: {best_busy_var[2]}")
    print(f"Variance: {best_busy_var[0]:.2f}  (n={len(best_busy_var[3])})")

    print("\n=== Quietest window (lowest RTT variance) ===")
    print(f"Start: {best_quiet_var[1]}  End: {best_quiet_var[2]}")
    print(f"Variance: {best_quiet_var[0]:.2f}  (n={len(best_quiet_var[3])})")

    # Write out the mean-based busy/quiet windows as CSVs for plotting
    def write_csv(name, start, rtts):
        fname = f"{name}_window.csv"
        with open(fname, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["seconds_from_window_start", "rtt_ms"])
            for i, r in enumerate(rtts):
                writer.writerow([i, r])
        print(f"Wrote {fname} ({len(rtts)} points)")

    write_csv("busy", best_busy[1], best_busy[3])
    write_csv("quiet", best_quiet[1], best_quiet[3])

if __name__ == "__main__":
    main()
