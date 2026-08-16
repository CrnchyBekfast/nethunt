#!/usr/bin/env python3
"""
evidence_log.py — running A4 evidence index, numbered E-1 upward, no gaps.

Every time you save something worth citing (a raw command output file, a
photo, a whois lookup, a survey run), log it here immediately — don't try
to reconstruct the list the night before submission.

Usage:
    python scripts/evidence_log.py add \\
        --type "command output" \\
        --who "Ritwik Sehrawat, 2024AM10227" \\
        --where "Kailash Hostel" \\
        --supports "A1 gateway / A1 diagram" \\
        --file data/raw/a1_local_snapshot_20260815_213000.txt

    python scripts/evidence_log.py list
"""
import argparse
import csv
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import EVIDENCE

INDEX = EVIDENCE / "evidence_index.csv"
FIELDS = ["e_number", "type", "who", "when", "where", "file", "supports"]


def load():
    if not INDEX.exists():
        return []
    with open(INDEX, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows):
    with open(INDEX, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def cmd_add(args):
    rows = load()
    n = len(rows) + 1
    rows.append({
        "e_number": f"E-{n}",
        "type": args.type,
        "who": args.who,
        "when": time.strftime("%Y-%m-%d %H:%M:%S"),
        "where": args.where,
        "file": args.file or "",
        "supports": args.supports,
    })
    save(rows)
    print(f"Logged E-{n} ({args.type}) -> supports: {args.supports}")


def cmd_list(_args):
    rows = load()
    if not rows:
        print("No evidence logged yet.")
        return
    for r in rows:
        print(f"{r['e_number']:>5}  [{r['type']}]  {r['when']}  {r['where']}")
        print(f"       supports: {r['supports']}")
        if r["file"]:
            print(f"       file: {r['file']}")
    print(f"\n{len(rows)} items. Handout wants 10-15, numbered with no gaps "
          "— this file guarantees that as long as you only ever append.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    add_p = sub.add_parser("add")
    add_p.add_argument("--type", required=True,
                        choices=["photo", "command output", "lookup", "survey"])
    add_p.add_argument("--who", required=True)
    add_p.add_argument("--where", required=True)
    add_p.add_argument("--supports", required=True)
    add_p.add_argument("--file", default="")
    add_p.set_defaults(func=cmd_add)

    list_p = sub.add_parser("list")
    list_p.set_defaults(func=cmd_list)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
