#!/usr/bin/env python3
"""
a1_local_snapshot.py — COL334 A1, Part A1 "Your Path Out"

Grabs the raw command output you need for A1: interface config, routing
table / default gateway (= T1), a default-command traceroute (exactly the
handout's appendix command, whatever protocol it resolves to), a
supplementary IPv4-forced traceroute (labeled as such — some campus
hostnames resolve IPv6-first, which makes the default trace all-IPv6 and
gives whois nothing to work with), and whois for the first three PUBLIC
IPv4 hops found across either trace. Everything is saved as evidence-ready
raw text under data/raw/, with a header you can drop straight into A4.

Per course Piazza clarification, CLI evidence does NOT need a placard —
it needs to be defensibly yours instead, so every raw file here is stamped
with identity_stamp() (whoami + hostname).

Usage:
    python scripts/a1_local_snapshot.py \\
        --who "Ritwik Sehrawat, 2024AM10227" \\
        --where "Kailash Hostel room 214, Wi-Fi"
"""
import argparse
import ipaddress
import pathlib
import platform
import re
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import RAW, TARGETS, identity_stamp


def run(cmd, timeout=60):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return out.stdout + (("\n--- stderr ---\n" + out.stderr) if out.stderr.strip() else "")
    except FileNotFoundError:
        return f"!! command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return f"!! timed out after {timeout}s"
    except Exception as exc:
        return f"!! failed: {exc}"


def is_windows():
    return platform.system().lower().startswith("win")


def _looks_like_bare_address(s: str) -> bool:
    """True for a line that's just an address with no 'Label . . . :' prefix
    — used to catch the IPv4 continuation line under a dual-stack
    'Default Gateway' entry in Windows ipconfig output."""
    return bool(s) and " . " not in s and bool(re.match(r"^[0-9a-fA-F:.%]+$", s))


def find_gateway(iface_text: str, route_text: str) -> str:
    """Best-effort gateway extraction, IPv4-preferring. Verify by eye
    against the raw output below — this is a convenience, not proof."""
    if is_windows():
        lines = iface_text.splitlines()
        candidates = []
        for i, line in enumerate(lines):
            if "Default Gateway" in line and ":" in line:
                val = line.split(":", 1)[1].strip()
                if val:
                    candidates.append(val)
                if i + 1 < len(lines):
                    nxt = lines[i + 1].strip()
                    if _looks_like_bare_address(nxt):
                        candidates.append(nxt)
        for c in candidates:
            if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", c):
                return c  # prefer IPv4
        if candidates:
            return candidates[0]  # fall back to whatever we found (e.g. IPv6-only)
        return "NOT FOUND — read the raw output by hand"
    else:
        for line in route_text.splitlines():
            line = line.strip()
            if line.startswith("default"):
                parts = line.split()
                if "via" in parts:
                    return parts[parts.index("via") + 1]
        return "NOT FOUND — read the raw output by hand"


def extract_ipv4_hops(trace_text: str):
    ips = []
    for line in trace_text.splitlines():
        m = re.search(r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b", line)
        if m and m.group(1) not in ips:
            ips.append(m.group(1))
    return ips


def is_public_ip(ip: str) -> bool:
    try:
        return not ipaddress.ip_address(ip).is_private
    except ValueError:
        return False


def whois_lookup(ip: str) -> str:
    try:
        out = subprocess.run(["whois", ip], capture_output=True, text=True, timeout=20)
        return out.stdout or out.stderr
    except FileNotFoundError:
        return ("!! whois not found — install it (apt/brew install whois), or "
                 "use an online whois lookup and paste the result in by hand")
    except subprocess.TimeoutExpired:
        return "!! whois timed out"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--who", required=True, help='e.g. "Ritwik Sehrawat, 2024AM10227"')
    ap.add_argument("--where", required=True, help='e.g. "Kailash Hostel, Wi-Fi"')
    ap.add_argument("--confirm-target", default=TARGETS["T2"],
                     help="target to traceroute to confirm gateway is hop 1")
    args = ap.parse_args()

    win = is_windows()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")

    iface_cmd = ["ipconfig", "/all"] if win else ["ip", "addr"]
    route_cmd = ["route", "print"] if win else ["ip", "route"]
    # Default command — exactly the handout appendix, no protocol forcing.
    trace_cmd = (["tracert", "-d", "-h", "10", args.confirm_target] if win
                 else ["traceroute", "-n", "-m", "10", args.confirm_target])
    # Supplementary — forces IPv4. Only needed/run if the default trace
    # above turns out to carry no IPv4 hops (e.g. an AAAA-first resolve on
    # a dual-stack network), so whois has something to work with.
    trace_cmd_v4 = (["tracert", "-4", "-d", "-h", "10", args.confirm_target] if win
                    else ["traceroute", "-4", "-n", "-m", "10", args.confirm_target])

    iface_out = run(iface_cmd)
    route_out = run(route_cmd)
    trace_out = run(trace_cmd, timeout=90)

    gateway = find_gateway(iface_out, route_out)

    default_hops = extract_ipv4_hops(trace_out)
    trace_v4_block = ""
    if not default_hops:
        cmdline_v4, trace_v4_out = " ".join(trace_cmd_v4), run(trace_cmd_v4, timeout=90)
        trace_v4_block = (
            f"\n\n[supplementary — default trace above had no IPv4 hops to "
            f"whois, likely an IPv6-preferring resolve; NOT a replacement "
            f"for the default command above, just an addition]\n"
            f"$ {cmdline_v4}\n{trace_v4_out}"
        )
        default_hops = extract_ipv4_hops(trace_v4_out)

    public_hops = [ip for ip in default_hops if is_public_ip(ip)][:3]
    whois_blocks = [f"$ whois {ip}\n{whois_lookup(ip)}" for ip in public_hops]
    whois_text = ("\n\n".join(whois_blocks) if whois_blocks else
                  "(no public IPv4 hops found within the first 10 of either "
                  "trace — try a farther --confirm-target, e.g. www.mit.edu, "
                  "or note this as a finding: your gateway/ISP may be handing "
                  "you a very short, all-private-or-IPv6 path to this target)")

    header = (
        f"Who: {args.who}\n"
        f"When: {stamp}\n"
        f"Where: {args.where}\n"
        f"{identity_stamp()}\n"
        f"Guessed T1 (default gateway, IPv4-preferring): {gateway}\n"
        f"  -> verify by eye against the interface/route output below\n"
        f"  -> verify hop 1 of the traceroute below matches this IP\n"
        f"Supports: A1 diagram (device/interface/gateway/DNS), A1 whois-owner "
        f"tags for first 3 public hops, A4 evidence item(s)\n"
        + "=" * 70
    )

    sections = [
        f"$ {' '.join(iface_cmd)}\n{iface_out}",
        f"$ {' '.join(route_cmd)}\n{route_out}",
        f"[default command, per handout appendix]\n$ {' '.join(trace_cmd)}\n{trace_out}"
        + trace_v4_block,
        f"--- whois: first 3 public IPv4 hops ---\n{whois_text}",
    ]

    body = header + "\n\n" + "\n\n".join(sections)

    fname = f"a1_local_snapshot_{stamp.replace(':', '').replace(' ', '_')}.txt"
    out_path = RAW / fname
    out_path.write_text(body, encoding="utf-8")

    print(body)
    print(f"\nSaved to {out_path}")
    print("Reminder: this raw text IS your evidence — cite it directly in A4. "
          "Separately, photograph the physical wall port/AP nearest you with "
          "a handwritten placard (roll numbers, date, location) — that photo "
          "does NOT come from this script.")
    print("Next: python scripts/evidence_log.py add --type \"command output\" "
          f"--who \"{args.who}\" --where \"{args.where}\" "
          "--supports \"A1 gateway/whois\" --file " + str(out_path))


if __name__ == "__main__":
    main()
