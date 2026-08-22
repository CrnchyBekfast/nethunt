#!/usr/bin/env python3
"""
compute_rtt_stats.py — COL334 Assignment 1, A3.1 and A3.2

Computes min/median/max RTT from a list of raw ping RTT values
(used since macOS ping only reports min/avg/max/stddev, not median),
and performs linear regression (slope/intercept) for A3.2's
transmission-delay-vs-packet-size analysis.

Usage:
    Edit the `datasets` dictionary below with your own raw ping values
    (extracted from `ping -c N <target>` output), then run:

        python3 compute_rtt_stats.py

No external dependencies beyond the standard library and numpy
(for the linear regression in the A3.2 section).
"""

import statistics

try:
    import numpy as np
    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False


def rtt_stats(values, label=""):
    """Print min/median/max/mean for a list of RTT values (ms)."""
    n = len(values)
    mn = min(values)
    md = statistics.median(values)
    mx = max(values)
    mean = statistics.mean(values)
    print(f"{label}: n={n}  min={mn:.3f}ms  median={md:.3f}ms  "
          f"max={mx:.3f}ms  mean={mean:.3f}ms")
    return {"n": n, "min": mn, "median": md, "max": mx, "mean": mean}


def linear_fit(sizes, rtts, label=""):
    """Least-squares linear regression: rtt = slope * size + intercept."""
    if not HAVE_NUMPY:
        raise RuntimeError("numpy required for linear_fit(); pip install numpy")
    sizes = np.array(sizes, dtype=float)
    rtts = np.array(rtts, dtype=float)
    slope, intercept = np.polyfit(sizes, rtts, 1)
    print(f"{label}: slope={slope:.6f} ms/byte  intercept={intercept:.4f} ms")
    return slope, intercept


# ---------------------------------------------------------------------
# A3.1 — min/median/max for each of T1-T5 (50 pings each)
# Fill in your own raw values, extracted from each `ping -c 50 <target>`
# run's individual "time=X ms" lines.
# ---------------------------------------------------------------------

datasets_a31 = {
    "T1 (gateway)": [
        8.841, 2.742, 2.956, 45.992, 89.565, 6.639, 7.170, 6.649, 5.191, 8.156,
        8.734, 3.871, 3.143, 3.206, 2.842, 67.396, 2.590, 51.407, 3.098, 9.725,
        8.631, 3.223, 4.055, 3.191, 2.859, 7.147, 7.966, 7.826, 5.362, 108.552,
        77.093, 131.351, 2.756, 8.636, 4.263, 3.052, 3.326, 4.186, 6.390, 3.193,
        2.824, 3.066, 2.641, 3.017, 116.668, 3.426, 3.070, 9.644, 2.520, 7.896,
    ],
    "T2 (www.iitd.ac.in)": [
        2.837, 2.741, 2.150, 6.215, 6.182, 2.059, 45.496, 22.895, 68.650, 2.867,
        2.274, 6.385, 4.626, 2.651, 6.302, 5.997, 2.111, 2.231, 2.579, 2.119,
        12.702, 55.879, 97.373, 6.010, 2.555, 6.378, 3.439, 6.933, 5.998, 7.586,
        6.486, 6.003, 5.829, 29.492, 92.811, 2.135, 2.203, 6.568, 2.050, 8.009,
        3.655, 3.435, 2.792, 2.709, 2.366, 2.682, 4.727, 10.250, 47.316, 97.403,
    ],
    # Add T3, T4 (TCP-based), T5 similarly if you want this script
    # to reproduce every number in your report from raw data.
}

if __name__ == "__main__":
    print("=== A3.1 — RTT stats per target ===")
    for label, vals in datasets_a31.items():
        rtt_stats(vals, label)

    print()
    print("=== A3.2 — size-sweep linear regression ===")
    sizes = [64, 256, 512, 1024, 1400]
    t1_min_rtts = [2.622, 2.937, 2.617, 3.160, 3.137]
    t3_min_rtts = [41.545, 41.493, 39.777, 42.570, 42.096]

    if HAVE_NUMPY:
        linear_fit(sizes, t1_min_rtts, "T1")
        linear_fit(sizes, t3_min_rtts, "T3")
    else:
        print("numpy not installed — skipping regression. "
              "Run: pip install numpy --break-system-packages")
