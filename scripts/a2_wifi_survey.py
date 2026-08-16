#!/usr/bin/env python3
"""
a2_wifi_survey.py — COL334 A1, Part A2.2 "The wireless layer"

Runs (or parses saved output from) your OS's Wi-Fi scan command and appends
structured rows to a running CSV: SSID, BSSID, band, channel, signal,
location, timestamp. Run once per location — handout wants 3+ locations.

Scan commands used:
    Linux:   nmcli -t -f SSID,BSSID,CHAN,SIGNAL,FREQ dev wifi list
    macOS:   .../Apple80211.framework/.../airport -s
    Windows: netsh wlan show networks mode=bssid

Usage:
    python scripts/a2_wifi_survey.py --location "Library, 2nd floor"

    # or, if the scan command needs sudo / isn't available directly, run
    # it yourself and pipe the output in:
    nmcli -t -f SSID,BSSID,CHAN,SIGNAL,FREQ dev wifi list | \\
        python scripts/a2_wifi_survey.py --location "..." --stdin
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
from config import RAW, PROCESSED

SYS = platform.system().lower()


def scan_linux():
    cmd = ["nmcli", "-t", "-f", "SSID,BSSID,CHAN,SIGNAL,FREQ", "dev", "wifi", "list"]
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def scan_windows():
    cmd = ["netsh", "wlan", "show", "networks", "mode=bssid"]
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def scan_macos():
    airport = ("/System/Library/PrivateFrameworks/Apple80211.framework/"
               "Versions/Current/Resources/airport")
    return subprocess.run([airport, "-s"], capture_output=True, text=True).stdout


def parse_linux(raw):
    rows = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        parts = line.split(":")
        if len(parts) < 5:
            continue
        ssid, bssid, chan, signal, freq = parts[:5]
        band = "5GHz" if freq.startswith("5") else "2.4GHz"
        rows.append((ssid, bssid, band, chan, signal))
    return rows


def parse_macos(raw):
    rows = []
    for line in raw.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 6:
            continue
        ssid, bssid, signal, chan = parts[0], parts[1], parts[2], parts[3]
        band = "5GHz" if chan.isdigit() and int(chan) > 14 else "2.4GHz"
        rows.append((ssid, bssid, band, chan, signal))
    return rows


CHANNEL_RE = re.compile(r"^Channel\s*:\s*(.+)$")
BAND_RE = re.compile(r"^Band\s*:\s*(.+)$")


def parse_windows(raw):
    """netsh's real field order per BSSID is: BSSID, Signal, Radio type,
    [Band], Channel, Bss Load (Connected Stations, Channel Utilization,
    Medium Available Capacity), ... — so we can only safely emit a row
    once we've seen a new BSSID/SSID header (meaning the previous block
    is complete) or hit end of input.

    Two real gotchas this handles:
    - 'Channel Utilization: 9 (3 %)' starts with the same word as the
      real 'Channel : 44' field. A prefix match on 'Channel' clobbers the
      real channel with the utilization percentage — CHANNEL_RE requires
      ':' immediately (after optional whitespace) following 'Channel',
      which 'Channel Utilization:' never satisfies.
    - Some netsh builds print an explicit 'Band : 5 GHz' line — prefer
      that over inferring band from the channel number when it's present.
    An empty SSID is real data, not a parse failure: netsh prints an
    unnamed SSID block for hidden/unlabeled networks, and we keep it
    rather than drop it.
    """
    rows = []
    ssid = None
    cur = None  # dict for the BSSID currently being parsed, or None

    def flush():
        if cur and cur.get("bssid"):
            rows.append((ssid, cur["bssid"], cur.get("band"),
                         cur.get("chan"), cur.get("signal")))

    for raw_line in raw.splitlines():
        line = raw_line.strip()
        if line.startswith("SSID") and ":" in line and "BSSID" not in line:
            flush()
            cur = None
            ssid = line.split(":", 1)[1].strip()  # may be "" — hidden/unnamed network
        elif line.startswith("BSSID") and ":" in line:
            flush()
            cur = {"bssid": line.split(":", 1)[1].strip()}
        elif line.startswith("Signal") and ":" in line and cur is not None:
            cur["signal"] = line.split(":", 1)[1].strip()
        elif cur is not None and BAND_RE.match(line):
            cur["band"] = BAND_RE.match(line).group(1).strip().replace(" ", "")
        elif cur is not None and CHANNEL_RE.match(line):
            chan = CHANNEL_RE.match(line).group(1).strip()
            cur["chan"] = chan
            if "band" not in cur:  # only infer if no explicit Band line seen
                cur["band"] = "5GHz" if chan.isdigit() and int(chan) > 14 else "2.4GHz"
    flush()  # last block in the file has no following header to trigger it
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--location", required=True)
    ap.add_argument("--stdin", action="store_true",
                     help="read scan output from stdin instead of running the command")
    args = ap.parse_args()

    if args.stdin:
        raw = sys.stdin.read()
        parser = {"linux": parse_linux, "darwin": parse_macos,
                   "windows": parse_windows}.get(SYS, parse_linux)
    elif SYS == "linux":
        raw, parser = scan_linux(), parse_linux
    elif SYS == "darwin":
        raw, parser = scan_macos(), parse_macos
    elif SYS.startswith("win"):
        raw, parser = scan_windows(), parse_windows
    else:
        sys.exit(f"Unsupported OS: {SYS} — run the scan yourself and use --stdin")

    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    safe_loc = args.location.replace(" ", "_").replace(",", "")
    raw_path = RAW / f"a2_wifi_{safe_loc}_{stamp.replace(':', '')}.txt"
    raw_path.write_text(f"Location: {args.location}\nWhen: {stamp}\n\n{raw}", encoding="utf-8")

    rows = parser(raw)
    csv_path = PROCESSED / "a2_wifi_survey.csv"
    write_header = not csv_path.exists()
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(["timestamp", "location", "ssid", "bssid", "band", "channel", "signal"])
        for ssid, bssid, band, chan, signal in rows:
            w.writerow([stamp, args.location, ssid, bssid, band, chan, signal])

    print(f"{len(rows)} networks recorded at '{args.location}'")
    print(f"Raw (evidence): {raw_path}")
    print(f"Appended to: {csv_path}")
    print("If you're using a photo as the A4 evidence item for this survey, "
          "don't forget the handwritten placard in the same shot.")


if __name__ == "__main__":
    main()