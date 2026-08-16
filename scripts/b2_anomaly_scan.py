#!/usr/bin/env python3
"""
b2_anomaly_scan.py — COL334 A1, Part B2 "The Hunt" — a spotting scope, not
an answer key.

netlab_gen.py plants 3-6 of these flavours in your own traffic (yours only
— your teammate's plants are different, seeded from their roll number):
    - a repeating fixed-interval beacon
    - an unusually long / stranger-than-real DNS hostname
    - a cleartext password in an HTTP POST body
    - a rapid burst of tiny packets across many ports (a sweep)
    - a packet whose TTL doesn't match its neighbours
    - traffic using one protocol's normal port for something else

This script surfaces CANDIDATES for each flavour via tshark, with a
starting display filter for each. You still have to open the frames,
confirm what's actually there, and tighten the filter until it isolates
exactly the anomaly — that's explicitly the graded skill (B2 marks a
correct value AND a tight filter separately, and a correct answer with a
loose filter like ip.addr==X scores about a third).

Usage:
    python scripts/b2_anomaly_scan.py data/captures/2024AM10227_D1_W1.pcapng
"""
import subprocess
import sys
from collections import Counter, defaultdict


def tshark_fields(pcap, filter_expr, fields):
    cmd = ["tshark", "-r", pcap, "-Y", filter_expr, "-T", "fields"]
    for fld in fields:
        cmd += ["-e", fld]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        sys.exit("tshark not found — install Wireshark / add it to PATH")
    return [line.split("\t") for line in out.stdout.splitlines() if line.strip()]


def candidate_beacon(pcap):
    print("\n--- candidate: fixed-interval repeating flow ---")
    print("filter to start from: udp.dstport >= 20001 && udp.dstport <= 20040")
    rows = tshark_fields(pcap, "udp.dstport >= 20001 && udp.dstport <= 20040",
                          ["frame.time_relative", "ip.dst", "udp.dstport"])
    times = sorted(float(r[0]) for r in rows if r)
    if len(times) > 2:
        gaps = [round(b - a, 1) for a, b in zip(times, times[1:])]
        print(f"  {len(times)} packets, inter-arrival gaps: {gaps}")
    elif rows:
        print(f"  {len(rows)} packet(s) — not enough to confirm a repeat interval")


def candidate_long_dns(pcap):
    print("\n--- candidate: unusually long DNS names ---")
    print("filter to start from: dns.qry.name.len > 40")
    rows = tshark_fields(pcap, "dns.qry.name.len > 40",
                          ["frame.number", "dns.qry.name", "dns.qry.name.len"])
    for r in rows[:15]:
        print(" ", r)
    if len(rows) > 15:
        print(f"  ... and {len(rows) - 15} more")


def candidate_cleartext_cred(pcap):
    print("\n--- candidate: cleartext credentials ---")
    print('filter to start from: http.request.method == "POST"')
    rows = tshark_fields(pcap, 'http.request.method == "POST"',
                          ["frame.number", "http.request.full_uri",
                           "urlencoded-form.value"])
    for r in rows[:15]:
        print(" ", r)


def candidate_port_sweep(pcap):
    print("\n--- candidate: rapid burst across many ports ---")
    print("filter to start from: tcp.flags.syn == 1 && tcp.flags.ack == 0")
    rows = tshark_fields(pcap, "tcp.flags.syn == 1 && tcp.flags.ack == 0",
                          ["frame.time_relative", "ip.dst", "tcp.dstport"])
    by_dst = defaultdict(list)
    for r in rows:
        if len(r) == 3:
            by_dst[r[1]].append((float(r[0]), r[2]))
    for dst, hits in by_dst.items():
        ports = {h[1] for h in hits}
        if len(ports) > 10:
            tspan = max(h[0] for h in hits) - min(h[0] for h in hits)
            print(f"  {dst}: {len(ports)} distinct ports over {tspan:.1f}s — sweep candidate")


def candidate_ttl_anomaly(pcap):
    print("\n--- candidate: TTL outliers ---")
    print("filter to start from: ip.ttl < 32  (compare against your OS's normal TTL)")
    rows = tshark_fields(pcap, "ip", ["frame.number", "ip.src", "ip.ttl"])
    ttl_counts = Counter(r[2] for r in rows if len(r) == 3)
    common = ttl_counts.most_common(3)
    print(f"  most common TTLs in this capture: {common}")
    outliers = [r for r in rows if len(r) == 3 and r[2] not in dict(common)]
    for r in outliers[:15]:
        print(" ", r)


def candidate_wrong_port(pcap):
    print("\n--- candidate: wrong-port protocol use ---")
    print("filter to start from: tcp.port == 8443 || tcp.port == 9443 || tcp.port == 10443")
    rows = tshark_fields(pcap, "tcp.port == 8443 || tcp.port == 9443 || tcp.port == 10443",
                          ["frame.number", "ip.dst", "tcp.dstport"])
    for r in rows[:15]:
        print(" ", r)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: b2_anomaly_scan.py <capture.pcapng>")
    pcap = sys.argv[1]
    print(f"Scanning {pcap} for B2 candidates ...")
    candidate_beacon(pcap)
    candidate_long_dns(pcap)
    candidate_cleartext_cred(pcap)
    candidate_port_sweep(pcap)
    candidate_ttl_anomaly(pcap)
    candidate_wrong_port(pcap)
    print("\nNot every flavour is necessarily in your seed — report what you "
          "actually find, not what you assume should be there. Cross-check "
          "against your matching netlab_gen_*.log (it records exactly what "
          "it sent), but note it does NOT hand you the SEED_TAG/TOKEN "
          "decode or the interval — that part is still on you.")


if __name__ == "__main__":
    main()
