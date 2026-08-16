#!/usr/bin/env python3
"""
a2_traceroute_batch.py — COL334 A1, Part A2.1 "The router hunt"

Runs traceroute/tracert against every destination in a list file, saves
each raw run as evidence, and writes a parsed CSV of
(destination, hop_pos, hop_ip, rtt_ms) rows for a2_hop_aggregate.py.

Per course Piazza clarification: if default UDP traceroute returns all
'* * *' (campus firewalls dropping ICMP/UDP), a TCP-SYN probe
(traceroute -T -p 443, i.e. "tcptraceroute style") is permitted as a
supplementary probe — but the handout still wants the default-command
result documented too. Pass --tcp-fallback to run both and save both.

Destinations file format: one hostname/IP per line, '#' comments allowed.
Copy destinations_sample.txt to destinations.txt and extend it — A2.1
wants 10-15 destinations, not just the five the handout names.

Usage:
    python scripts/a2_traceroute_batch.py --dests destinations.txt
    python scripts/a2_traceroute_batch.py --dests destinations.txt --tcp-fallback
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
from config import RAW, PROCESSED, identity_stamp

WIN = platform.system().lower().startswith("win")


def run_traceroute(dest, timeout=150):
    """Default command, per the handout appendix — always run this one."""
    cmd = (["tracert", "-d", "-h", "20", dest] if WIN
           else ["traceroute", "-n", "-m", "20", dest])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return " ".join(cmd), out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        return " ".join(cmd), "!! timed out"
    except FileNotFoundError:
        return " ".join(cmd), f"!! {cmd[0]} not found"


def run_tcp_traceroute(dest, timeout=150):
    """Supplementary probe (Piazza-permitted), NOT a replacement for the
    default run above. Only meaningful on Linux/macOS."""
    if WIN:
        return None, "N/A on Windows — tracert already uses ICMP, not UDP"
    cmd = ["traceroute", "-n", "-m", "20", "-T", "-p", "443", dest]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return " ".join(cmd), out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        return " ".join(cmd), "!! timed out"
    except FileNotFoundError:
        return " ".join(cmd), f"!! {cmd[0]} not found"


def parse_hops(dest, raw_text):
    """Yields (dest, hop_pos, hop_ip, rtt_ms) for a single hop line.

    Handles both address families (IPv4 and IPv6 — some campus hostnames
    resolve IPv6-first, see a1_local_snapshot.py's notes) and both OS
    formats: Windows tracert puts the address LAST on the line, Linux/
    macOS traceroute -n puts it right after the hop number. A genuinely
    unresponsive hop ('* * *' / 'Request timed out') is tagged
    UNRESPONSIVE; a line we couldn't parse at all is tagged UNPARSED:<tok>
    rather than silently mislabeled as unresponsive — always spot-check
    the CSV against the raw text regardless.
    """
    rows = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped or not stripped[0].isdigit():
            continue
        parts = stripped.split()
        try:
            pos = int(parts[0])
        except ValueError:
            continue

        if "Request timed out" in stripped or parts[1:4] == ["*", "*", "*"]:
            rows.append((dest, pos, "UNRESPONSIVE", ""))
            continue

        rtt_match = re.search(r"([\d.]+)\s*ms", stripped)
        rtt = rtt_match.group(1) if rtt_match else ""

        def looks_like_address(tok):
            tok = tok.strip(").,")
            if not re.match(r"^[0-9a-fA-F.:%]+$", tok):
                return False
            return "." in tok or ":" in tok

        candidates = [parts[-1]] + ([parts[1]] if len(parts) > 1 else [])
        ip = next((c.strip(").,") for c in candidates if looks_like_address(c)), None)

        if ip:
            rows.append((dest, pos, ip, rtt))
        else:
            rows.append((dest, pos, f"UNPARSED:{parts[-1]}", rtt))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dests", required=True, help="path to destinations list file")
    ap.add_argument("--tcp-fallback", action="store_true",
                     help="also run traceroute -T -p 443 per destination and save both")
    args = ap.parse_args()

    dest_lines = [
        l.strip() for l in pathlib.Path(args.dests).read_text().splitlines()
        if l.strip() and not l.strip().startswith("#")
    ]

    stamp = time.strftime("%Y%m%d_%H%M%S")
    raw_path = RAW / f"a2_traceroutes_{stamp}.txt"
    csv_path = PROCESSED / f"a2_traceroute_hops_{stamp}.csv"

    all_rows = []
    with open(raw_path, "w", encoding="utf-8") as rawf:
        rawf.write(identity_stamp() + "\n" + "=" * 70 + "\n\n")
        for dest in dest_lines:
            print(f"traceroute -> {dest}")
            cmdline, raw_out = run_traceroute(dest)
            rawf.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] $ {cmdline}\n")
            rawf.write(raw_out + "\n" + "-" * 70 + "\n\n")
            all_rows.extend(parse_hops(dest, raw_out))

            if args.tcp_fallback:
                print(f"  + tcp fallback -> {dest}")
                tcp_cmdline, tcp_out = run_tcp_traceroute(dest)
                if tcp_cmdline:
                    rawf.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] "
                               f"(supplementary, not the default command) "
                               f"$ {tcp_cmdline}\n")
                    rawf.write(tcp_out + "\n" + "-" * 70 + "\n\n")
                    all_rows.extend(parse_hops(dest + " (tcp)", tcp_out))

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["destination", "hop_pos", "hop_ip", "rtt_ms"])
        w.writerows(all_rows)

    print(f"\nRaw output (evidence-grade): {raw_path}")
    print(f"Parsed hops: {csv_path}")
    print("Spot-check the parsed CSV against the raw text before trusting it.")
    if args.tcp_fallback:
        print("Rows tagged '<dest> (tcp)' came from the supplementary TCP "
              "probe — keep them distinguishable from the default-command "
              "rows in your hop table, and document why you needed both.")


if __name__ == "__main__":
    main()