#!/usr/bin/env python3
"""
decode_dns_token.py — COL334 Assignment 1, B2 (The Hunt)

netlab_gen.py encodes a random 8-character token as a base32 label
and embeds it in a long, anomalous DNS hostname:

    label = base64.b32encode(token.encode()).decode().rstrip("=").lower()
    hostname = f"{label}-{i:02d}.probe.col334.lab"

This script reverses that encoding: given the label observed in a
captured DNS query (e.g. via Wireshark/tshark), it recovers the
original TOKEN value needed for B2's report block.

Usage:
    python3 decode_dns_token.py <label>

Example:
    python3 decode_dns_token.py gvatqqsdgvhdo
    -> Decoded TOKEN: 5A8BC5N7
"""

import base64
import sys


def decode_label(label: str) -> str:
    """Reverse netlab_gen.py's base32 encoding of the anomaly token."""
    padded = label.upper()
    # base32 requires the input length to be a multiple of 8; the
    # original script strips '=' padding characters before lowercasing,
    # so we need to re-add them here.
    while len(padded) % 8 != 0:
        padded += "="
    decoded_bytes = base64.b32decode(padded)
    return decoded_bytes.decode()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 decode_dns_token.py <label>")
        print("Example: python3 decode_dns_token.py gvatqqsdgvhdo")
        sys.exit(1)

    label = sys.argv[1]
    try:
        token = decode_label(label)
        print(f"Label:         {label}")
        print(f"Decoded TOKEN: {token}")
    except Exception as e:
        print(f"Error decoding label '{label}': {e}")
        print("Check that the label was copied exactly as it appears "
              "in the DNS query (before the '-NN.probe.col334.lab' suffix).")
        sys.exit(1)
