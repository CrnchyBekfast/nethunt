#!/usr/bin/env python3
"""
predict_seed_plan.py — COL334 Assignment 1, B2 (The Hunt)

Locally replicates netlab_gen.py's deterministic make_plan() function
to predict, for a given roll number, exactly which anomaly classes
will be planted and with what parameters (ports, TTL, token, interval,
counts) — WITHOUT running the actual traffic generator.

This is possible because make_plan() depends only on:
    sha256(roll.strip().upper() + COURSE_SALT)
and NOT on --day/--window, so the output is identical for every
capture session for a given roll number.

Rationale for using this: it lets you target your Wireshark hunt
precisely (know what to search for in advance) rather than searching
blindly for all 6 possible anomaly types. The actual verification —
finding the real frames in your capture and writing tight display
filters — is still done directly in Wireshark/tshark; this script
only predicts what the search should find, and the printed SEED_TAG
can be directly compared against what netlab_gen.py itself printed
when you ran it, as a correctness check.

Usage:
    python3 predict_seed_plan.py <ROLL_NUMBER>

Example:
    python3 predict_seed_plan.py 2024CS10388
"""

import base64
import hashlib
import random
import sys

COURSE_SALT = "col334-2026-a1-7f3d9b2e4c81a065"

CLASS_PROB = {
    "beacon": 0.85,
    "dns_token": 0.80,
    "cleartext_cred": 0.65,
    "port_sweep": 0.70,
    "ttl_anomaly": 0.70,
    "wrong_port": 0.60,
}

USERNAMES = ["mfarooq", "rsharma", "avinash", "kpillai", "dchatterjee",
             "snaidu", "tbhatia", "jvarghese", "nsingh", "pmehra"]


def make_plan(roll: str, salt: str) -> dict:
    """Exact reimplementation of netlab_gen.py's make_plan()."""
    roll = roll.strip().upper()
    digest = hashlib.sha256((roll + salt).encode()).hexdigest()
    rng = random.Random(int(digest[:16], 16))

    present = [c for c, p in CLASS_PROB.items() if rng.random() < p]
    ordered = sorted(CLASS_PROB, key=lambda c: -CLASS_PROB[c])
    while len(present) < 3:
        for c in ordered:
            if c not in present:
                present.append(c)
                break
    while len(present) > 6:
        present.remove(rng.choice(present))
    present = [c for c in ordered if c in present]

    plan = {
        "roll": roll,
        "seed_tag": digest[:8].upper(),
        "digest": digest,
        "classes": present,
        "params": {},
    }
    p = plan["params"]

    if "beacon" in present:
        p["beacon"] = {
            "interval_s": rng.randint(5, 19),
            "dst_port": rng.randint(20001, 20040),
            "payload_len": rng.choice([37, 53, 71, 89, 101]),
            "count": rng.choice([8, 10, 12]),
        }

    if "dns_token" in present:
        alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        token = "".join(rng.choice(alphabet) for _ in range(8))
        label = base64.b32encode(token.encode()).decode().rstrip("=").lower()
        p["dns_token"] = {
            "token": token,
            "label": label,
            "queries": rng.choice([4, 6, 8]),
        }

    if "cleartext_cred" in present:
        p["cleartext_cred"] = {
            "username": rng.choice(USERNAMES) + str(rng.randint(10, 99)),
            "password": "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789")
                                for _ in range(10)),
            "port": 8080,
            "path": "/portal/login",
        }

    if "port_sweep" in present:
        start = rng.randint(3000, 9000)
        count = rng.choice([24, 32, 48])
        p["port_sweep"] = {
            "start_port": start,
            "end_port": start + count - 1,
            "count": count,
        }

    if "ttl_anomaly" in present:
        p["ttl_anomaly"] = {
            "ttl": rng.choice([3, 5, 7, 11, 13, 17, 19, 23]),
            "dst_port": rng.randint(30001, 30040),
            "count": rng.choice([5, 7, 9]),
        }

    if "wrong_port" in present:
        p["wrong_port"] = {
            "port": rng.choice([8443, 9443, 10443]),
            "requests": rng.choice([3, 5]),
        }

    return plan


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 predict_seed_plan.py <ROLL_NUMBER>")
        sys.exit(1)

    roll = sys.argv[1]
    plan = make_plan(roll, COURSE_SALT)

    print(f"ROLL: {plan['roll']}")
    print(f"SEED_TAG: {plan['seed_tag']}")
    print(f"  (compare this against what netlab_gen.py printed when you "
          f"ran it — an exact match confirms this prediction is correct)")
    print()
    print(f"Classes present ({len(plan['classes'])} of 6 possible):")
    for cls in plan["classes"]:
        print(f"  - {cls}")
    absent = [c for c in CLASS_PROB if c not in plan["classes"]]
    if absent:
        print(f"Classes absent: {', '.join(absent)}")
    print()
    print("Parameters:")
    for cls, params in plan["params"].items():
        print(f"  {cls}: {params}")
