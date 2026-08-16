#!/usr/bin/env python3
"""
b1_byte_breakdown.py — COL334 A1, Part B1 Q2

"Your capture is unfiltered — what's the biggest non-workload consumer of
bytes?" Runs tshark's protocol hierarchy and conversation stats on a
capture so you can eyeball what's using bandwidth that isn't your
traceroute/ping/netlab_gen traffic.

Usage:
    python scripts/b1_byte_breakdown.py data/captures/2024AM10227_D1_W1.pcapng
"""
import subprocess
import sys


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: b1_byte_breakdown.py <capture.pcapng>")
    pcap = sys.argv[1]

    print("=== Protocol hierarchy (bytes by protocol) ===")
    subprocess.run(["tshark", "-r", pcap, "-q", "-z", "io,phs"])

    print("\n=== TCP conversations, sorted by bytes ===")
    subprocess.run(["tshark", "-r", pcap, "-q", "-z", "conv,tcp"])

    print("\n=== UDP conversations, sorted by bytes ===")
    subprocess.run(["tshark", "-r", pcap, "-q", "-z", "conv,udp"])

    print("\nRead top-down: your known workload is ICMP (pings/traceroute) "
          "and whatever netlab_gen.py emitted (check its matching .log for "
          "exact ports/protocols). Whatever's biggest that ISN'T those — "
          "name it (mDNS, QUIC/HTTP3 to a cloud service, OS telemetry, "
          "iCloud/Google sync, background app traffic, etc.) — that's your "
          "B1 Q2 answer.")


if __name__ == "__main__":
    main()
