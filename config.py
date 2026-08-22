"""
config.py — shared configuration for the COL334 Assignment 1 toolkit.

Import this from any script in scripts/ via:
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    from config import *

Every script in scripts/ already does this, so just run them from anywhere
and the paths resolve relative to this file, not your cwd.
"""

from pathlib import Path
import ipaddress

# ---------------------------------------------------------------------------
# Team identity — fill once, used everywhere for consistent naming.
# ---------------------------------------------------------------------------
ROLL_A = "2024AM10227"
ROLL_B = "2024CS10388"

# Handout rule: sort alphabetically, capitals, no spaces/hyphens, use this
# order in EVERY filename regardless of who uploads.
TEAM_ROLLS = sorted([ROLL_A, ROLL_B])
ROLL_1, ROLL_2 = TEAM_ROLLS
TEAM_TAG = f"{ROLL_1}_{ROLL_2}"

# ---------------------------------------------------------------------------
# Submission filenames (exact, per handout "Submission" section)
# ---------------------------------------------------------------------------
PARTA_PDF = f"A1_{TEAM_TAG}_partA.pdf"
PARTB_ZIP = f"A1_{TEAM_TAG}_partB.zip"

# ---------------------------------------------------------------------------
# Fixed targets. T1 is per-device/per-network and must be looked up live
# with a1_local_snapshot.py — never hardcode it, it changes when you move.
# ---------------------------------------------------------------------------
TARGETS = {
    "T1": None,                 # default gateway — resolved at runtime
    "T2": "www.iitd.ac.in",
    "T3": "8.8.8.8",
    "T4": "www.iitb.ac.in",
    "T5": "www.mit.edu",
}

# Rough great-circle distances for the A3.1 propagation-delay estimate.
# T4 and T5 are given directly in the handout. T1/T2/T3 are TODO — look
# them up yourself and cite the source in your report; these are only
# placeholders so the plotting script doesn't crash.
APPROX_DISTANCE_KM = {
    "T1": 0,          # one hop, effectively on-campus
    # T2 (www.iitd.ac.in) stays entirely on-campus end to end (tracert -4
    # from Wi-Fi/WB-05 never leaves 10.x/2001:df4:e000::/48 — confirmed
    # 2026-08-20, see data/raw/a2_traceroutes_20260821_*.txt). IIT Delhi's
    # campus is ~320 acres (~1.3 sq km) per multiple sources (e.g.
    # https://www.collegebatch.com/reviews/35733-indian-institute-of-technology-new-delhi,
    # https://vidyamandir.com/studyhub/iit-delhi/), so max possible
    # straight-line span is under ~1.5 km. 0.8 km used as a rough
    # hostel-to-CSC/data-center midpoint estimate — cite the campus-area
    # source, not this number, in the report; it's a placeholder shape,
    # not a measured distance.
    "T2": 0.8,
    # T3 (8.8.8.8) is anycast. Traced 2026-08-20 from Wi-Fi/WB-05: last
    # hop before Google's network is a Reliance-Jio-registered hop, RTT
    # to 8.8.8.8 is consistently ~39-40ms across 5 repeated traces (see
    # data/raw/lb_hunt/repeat_8888.txt). Mumbai is India's primary
    # international/peering gateway (most submarine cable landings +
    # NIXI/GPX Mumbai; Chennai is the secondary landing point) — see
    # https://en.wikipedia.org/wiki/Mumbai_IX and PeeringDB. No PTR/RDAP
    # data pinned the exact PoP city (Google doesn't publish it), so this
    # is an inference from India's internet topology, not a confirmed
    # location — treat as your best-effort estimate and say so.
    "T3": 1150,        # Delhi-Mumbai great-circle order of magnitude
    "T4": 1100,        # given in handout
    "T5": 12000,       # given in handout
}

# ---------------------------------------------------------------------------
# Capture days / windows. The handout leaves D1/D2 dates blank for your
# section — fill these in once you and your teammate lock them in.
# ---------------------------------------------------------------------------
CAPTURE_DAYS = {
    "D1": None,   # TODO: e.g. "18-08-2026"
    "D2": None,   # TODO: e.g. "19-08-2026"
}
CAPTURE_WINDOWS = {
    "W1": ("08:00", "11:00"),
    "W2": ("13:00", "16:00"),
    "W3": ("20:00", "23:00"),
}
CAPTURE_DURATION_S = 600  # 10 minutes exactly — short capture scores zero

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RAW = DATA / "raw"                # evidence-grade raw command output
PROCESSED = DATA / "processed"    # parsed CSVs, plots
CAPTURES = DATA / "captures"      # .pcapng files (both teammates' 12, for local analysis only)
LOGS = DATA / "logs"              # netlab_gen_*.log files (12)
EVIDENCE = DATA / "evidence"      # evidence_index.csv lives here

for _d in (RAW, PROCESSED, CAPTURES, LOGS, EVIDENCE):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Naming helpers — match the handout's required formats exactly.
# ---------------------------------------------------------------------------
def capture_filename(roll: str, day: int, window: int) -> str:
    """<ROLL>_D<d>_W<w>.pcapng — e.g. 2024AM10227_D1_W2.pcapng"""
    return f"{roll}_D{day}_W{window}.pcapng"


def log_filename(roll: str, day: int, window: int) -> str:
    """netlab_gen.py names this itself — don't rename it. Documented here
    only so scripts can find it: netlab_gen_<ROLL>_D<d>_W<w>.log"""
    return f"netlab_gen_{roll}_D{day}_W{window}.log"


def identity_stamp() -> str:
    """Per course Piazza clarification: command-output evidence does NOT
    need a placard (that's photos of AP/router only) — but you do need to
    be able to defend that YOU ran it, on your own device. The suggested
    proof is something like `whoami` / hostname / a device UUID somewhere
    in the session. This prepends whoami + hostname to every raw evidence
    file this toolkit writes, so that proof is automatic and consistent
    instead of something you have to remember to add by hand.
    """
    import subprocess
    import platform
    import time

    try:
        who = subprocess.run(["whoami"], capture_output=True, text=True,
                             timeout=5).stdout.strip()
    except Exception:
        who = "UNKNOWN"
    host = platform.node() or "UNKNOWN"
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    return (f"[identity proof — per course Piazza guidance, not a placard]\n"
             f"  whoami: {who}\n"
             f"  hostname: {host}\n"
             f"  captured: {stamp}")


def partb_zip_layout() -> str:
    return (
        f"{PARTB_ZIP}\n"
        f"├── report.pdf\n"
        f"├── captures/   12 .pcapng files — 6 per teammate\n"
        f"├── logs/       12 .log files — as netlab_gen named them\n"
        f"└── analysis/   your scripts, any language"
    )


# ---------------------------------------------------------------------------
# "Internal topology" filtering (A2.1: "for every distinct INTERNAL hop...
# build the internal topology graph"). IPv4 private ranges are unambiguous.
# IPv6 has no private-range equivalent for org networks, so we match
# against known campus prefixes instead.
# ---------------------------------------------------------------------------
CAMPUS_V6_PREFIXES = [
    # TODO: verify this is really IITD's full allocation, not just the
    # slice you happen to see. Inferred from '2001:df4:e000::/48' showing
    # up as the first few hops on every trace taken from campus Wi-Fi —
    # confirm against a couple more traces from a different building/SSID
    # before trusting it as complete.
    "2001:df4:e000::/48",
]


def is_internal_hop(ip: str) -> bool:
    """True for a hop that's part of the campus network (private IPv4, or
    inside a known campus IPv6 prefix) rather than out on the public
    internet. Used to keep A2.1's hop table and topology graph scoped to
    what the handout actually asks for — internal hops only."""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return False
    if addr.version == 4:
        return addr.is_private
    return any(addr in ipaddress.ip_network(prefix) for prefix in CAMPUS_V6_PREFIXES)