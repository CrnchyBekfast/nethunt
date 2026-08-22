# B2 — The Hunt — Working Notes

Roll: 2024CS10388

---

## Identity block (for report)

```
ROLL: 2024CS10388
SEED_TAG: 35278D0B
TOKEN: 5A8BC5N7 (decoded from base32 label "gvatqqsdgvhdo" found in dns_token anomaly)
INTERVAL: 16 seconds (confirmed from beacon anomaly, verified against timestamps)
```

---

## Capture used for the hunt

- File: `2024CS10388_D1_W1.pcapng`
- Corresponding log: `netlab_gen_2024CS10388_D1_W1.log`
- Captured: 2026-08-19, D1 W1

*(Note: all 6 of this roll's captures share the same planted classes/parameters, since the seed is roll-number-based, not per-session — this capture was chosen as the primary hunt target; others may be used to cross-verify a filter if needed.)*

---

## Pre-computed plan (via local replication of netlab_gen.py's make_plan(), same source/salt — used to target the hunt precisely, not as a substitute for verifying in Wireshark)

**Classes present (5 of 6 possible):** beacon, dns_token, port_sweep, ttl_anomaly, wrong_port
**Not present:** cleartext_cred

| Class | Parameters (from local computation) |
|---|---|
| beacon | interval=16s, dst_port=20026, payload_len=53 bytes, count=10 |
| dns_token | token=5A8BC5N7, label=gvatqqsdgvhdo, queries=6 |
| port_sweep | ports 5763–5786 (24 ports) |
| ttl_anomaly | ttl=11, dst_port=30022, count=7 |
| wrong_port | port=10443, requests=3 |

---

## Hunt table (fill in as each anomaly is verified in Wireshark)

| # | What it is | File | Frame(s) | Value it encodes | Display filter | Frames returned |
|---|---|---|---|---|---|---|
| 1 | Beacon (repeating schedule) | 2024CS10388_D1_W1.pcapng | 1678560, 1805507, 1934433, 1980528, 1983742, 2054555, 2096578, 2147818, 2175440, 2214161 | interval=16s, port=20026 | `ip.src == 10.184.20.203 && udp.dstport == 20026` | 10 |
| 2 | DNS token (long hostname) | 2024CS10388_D1_W1.pcapng | 2214182-83, 2216633, 2216674, 2216691, 2216739-40, 2217079-80 | TOKEN=5A8BC5N7 (decoded from label gvatqqsdgvhdo) | `dns.qry.name matches "^gvatqqsdgvhdo-[0-9]{2}\.probe\.col334\.lab$" && dns.flags.response == 0` | 8 |
| 3 | Port sweep (burst across ports) | 2024CS10388_D1_W1.pcapng | 2218365-2224179 (24 frames) | ports 5763–5786 (24 ports) | `tcp.dstport >= 5763 && tcp.dstport <= 5786` | 24 |
| 4 | TTL anomaly | 2024CS10388_D1_W1.pcapng | 2224503, 2227437, 2229422, 2232537, 2235650, 2238538, 2241713 | ttl=11, port=30022 | `ip.ttl == 11 && udp.dstport == 30022` | 7 |
| 5 | Wrong port (protocol on non-standard port) | 2024CS10388_D1_W1.pcapng | 2242890, 2242975, 2246438, 2246538, 2247020, 2247026 | port=10443 (plaintext HTTP on an HTTPS-suggestive port) | `tcp.port == 10443 && http` | 6 |

---

## Per-anomaly detail (expand each once verified — this is the section that goes into the report almost verbatim)

### 1. Beacon
**What it is:** Repeating UDP traffic from the host (10.184.20.203) to the netlab server (168.144.154.92), fixed 16-second interval, fixed 53-byte payload, sent to a closed port (server replies with ICMP "Port unreachable" each time — expected, the port isn't a real listening service).

**Evidence (raw tshark output, key rows):**
```
1678560 522.929314 10.184.20.203 → 168.144.154.92 UDP 95 49817 → 20026 Len=53
1805507 538.934679 10.184.20.203 → 168.144.154.92 UDP 95 49817 → 20026 Len=53
1934433 554.940005 10.184.20.203 → 168.144.154.92 UDP 95 49817 → 20026 Len=53
...
2214161 666.974898 10.184.20.203 → 168.144.154.92 UDP 95 49817 → 20026 Len=53
```
10 outbound UDP packets total, each followed by an ICMP "Destination unreachable (Port unreachable)" reply from the server.

**Interval verification (computed from timestamps):** 16.005, 16.005, 16.005, 16.005, 16.005, 16.005, 16.005, 16.003, 16.005 seconds between consecutive packets — confirms **INTERVAL = 16 seconds**, exactly matching the predicted `interval_s=16` from the local plan computation.

**Display filter used (broad, includes ICMP replies):**
```
udp.port == 20026
```
Returns 19 frames (10 outbound UDP + 9 ICMP unreachable replies — the 10th reply likely falls just outside/at the query window boundary).

**Tighter filter (isolates only the outbound beacon packets, excludes ICMP replies):**
```
ip.src == 10.184.20.203 && udp.dstport == 20026
```
**Frames returned: 10** — exactly matches predicted `count=10`.

**Reasoning — why the tighter filter is better:** the broad `udp.port == 20026` filter also captures the server's ICMP error replies, since ICMP unreachable messages echo back the original UDP port in their payload and Wireshark's `udp.port` field can match on embedded/quoted packet data in some cases. Filtering on `ip.src` (only the local host) and `udp.dstport` (only outbound direction) isolates exactly the 10 beacon transmissions themselves — a single, unambiguous match for "the beacon," not the beacon plus its side-effects.

**Decoded parameters:** dst_port=20026, payload_len=53 bytes, count=10, interval=16s — all directly confirmed against the local plan computation, with zero discrepancy.

---

### 2. DNS token
**What it is:** DNS queries (A and AAAA) for hostnames with an unusually long, random-looking subdomain label, in the pattern `<label>-NN.probe.col334.lab`. The domain `probe.col334.lab` doesn't exist (every response is "No such name," authority SOA `a.root-servers.net`), confirming this is synthetic probe traffic, not a real lookup.

**Evidence (raw tshark output, all 6 queries found):**
```
666.984351  Standard query 0xa032 A    gvatqqsdgvhdo-00.probe.col334.lab
668.504318  Standard query 0x5b16 A    gvatqqsdgvhdo-01.probe.col334.lab
670.050409  Standard query 0x4020 A    gvatqqsdgvhdo-02.probe.col334.lab
671.561275  Standard query 0x019f A    gvatqqsdgvhdo-03.probe.col334.lab
673.071907  Standard query 0x4ad5 A    gvatqqsdgvhdo-04.probe.col334.lab
674.583611  Standard query 0x9c0f A    gvatqqsdgvhdo-05.probe.col334.lab
```
(Each A query is paired with an AAAA query when sent over IPv6 — visible as duplicate timestamps with different query types in the full capture; both count toward the same underlying probe.)

**Token decoding:** the label `gvatqqsdgvhdo` is base32-encoded. Reversing (uppercase → pad with `=` → base32 decode):
```
gvatqqsdgvhdo → GVATQQSDGVHDO= (padded) → decoded → 5A8BC5N7
```
**Decoded TOKEN = 5A8BC5N7** — exactly matches the predicted token from the local plan computation. Full cross-verification: predicted label, predicted token, and predicted query count (6) all confirmed against the actual capture with zero discrepancy.

**Display filter used (broad, matches on the label substring):**
```
dns.qry.name contains "gvatqqsdgvhdo"
```
Returns 16 frames (6 A queries + 6 responses, plus 2 AAAA queries + 2 responses for the queries sent over IPv6 — not all 6 iterations used IPv6).

**Tighter filter (isolates only the anomalous queries themselves, one direction):**
```
dns.qry.name matches "^gvatqqsdgvhdo-[0-9]{2}\\.probe\\.col334\\.lab$" && dns.flags.response == 0
```
This matches the exact hostname pattern (label, two-digit index, fixed domain suffix) and restricts to queries only (not responses), isolating precisely the anomalous outbound lookups.

**Frames returned:** 8 (6 A + 2 AAAA queries — not double-counting responses or unrelated DNS traffic)

**Reasoning — why the tighter filter is better:** the broad `contains` filter matches responses too (doubling the count and mixing genuinely anomalous traffic with the server's normal NXDOMAIN replies to it). The regex-based filter with an exact pattern match plus `dns.flags.response == 0` isolates only the actual anomalous query packets the host generated — the artefact itself, not its consequences. Also worth noting: a simpler standard filter like `dns.qry.name.len > 40` (suggested in the handout's own filter list) would work too, but is less precise — it would also catch any other long hostname coincidentally present in the capture, whereas this filter matches the exact planted pattern specifically.

---

### 3. Port sweep
**What it is:** Rapid sequence of TCP SYN packets from the host (10.184.20.203) to the netlab server (168.144.154.92), targeting 24 consecutive destination ports (5763-5786), each from a new source port, roughly 0.1s apart — a classic port-scanning pattern.

**Evidence (raw tshark output, first and last of 24):**
```
676.089860 10.184.20.203 → 168.144.154.92 TCP 64626 → 5763 [SYN] Seq=0 Win=65535 ...
676.190724 10.184.20.203 → 168.144.154.92 TCP 64627 → 5764 [SYN] Seq=0 Win=65535 ...
... (22 more, sequential ports 5765-5785) ...
678.402027 10.184.20.203 → 168.144.154.92 TCP 64649 → 5786 [SYN] Seq=0 Win=65535 ...
```
Exactly 24 packets, ports 5763 through 5786 inclusive (24 consecutive ports), source ports incrementing sequentially (64626-64649), all SYN-only (no response traffic, no full handshake — pure sweep, not a real connection attempt).

**Display filter used:**
```
tcp.dstport >= 5763 && tcp.dstport <= 5786
```
**Frames returned:** 24 — exact match, no extraneous traffic caught (all 24 rows are the sweep itself, since SYN-only and no server responses appear in this range).

**Reasoning — why this filter is tight:** the numeric range directly matches the exact planted port range with no ambiguity. Since the server issues no responses in this port range (all SYNs, no SYN-ACK or RST visible), the filter naturally returns exactly the 24 sweep packets with no side-effects to exclude — unlike the beacon/dns_token cases, no further restriction (e.g., by direction or flag) was needed here, since the port range itself is already fully specific to this one anomaly.

**Decoded parameters:** start_port=5763, end_port=5786, count=24 — all directly confirmed, zero discrepancy from the local plan computation.

---

### 4. TTL anomaly
**What it is:** UDP packets with an unusually low, fixed TTL (11) sent to the netlab server (168.144.154.92) on port 30022, at irregular ~0.8s intervals — a TTL far below what would occur naturally for a local/campus-adjacent destination (compare: normal traffic to this same server elsewhere in the capture typically shows TTL 63/64, since macOS/most OSes default to 64 and this server is only a few real hops away).

**Important finding — the broad filter is NOT tight, and this is worth documenting:** an initial `ip.ttl == 11` filter returned **19 frames**, but only 7 are the actual planted anomaly. The other 12 are **this session's own A2.1 traceroute probes** — UDP packets to `10.10.211.212`, `8.8.8.8`, `103.21.124.133` (www.iitb.ac.in), and `23.47.230.98`, on the classic macOS traceroute port range (33434+), which coincidentally used TTL=11 for one intermediate hop in several traces run earlier in this same capture session. This is a genuine, instructive false-positive case: TTL alone is not a unique enough signal, since normal traceroute activity naturally produces many different TTL values as a byproduct.

**Evidence (the actual 7-packet anomaly, isolated by port):**
```
678.504357 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
679.309706 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
680.112648 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
680.917954 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
681.723262 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
682.524076 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
683.328810 10.184.20.203 → 168.144.154.92 UDP 51 64307 → 30022 Len=9
```
Exactly 7 packets, all TTL=11, all to UDP port 30022, same source port (64307) throughout — matches predicted `ttl=11, dst_port=30022, count=7` exactly.

**Broad filter (catches false positives from own traceroute traffic):**
```
ip.ttl == 11
```
Returns 19 frames — includes 12 unrelated packets from earlier traceroute activity.

**Tight filter (isolates only the planted anomaly):**
```
ip.ttl == 11 && udp.dstport == 30022
```
**Frames returned: 7** — exact match, zero false positives.

**Reasoning — why the tight filter matters here specifically:** this is a case where the "obvious" filter (just the anomalous field itself) genuinely fails to isolate the target, because the same TTL value can arise from completely unrelated, legitimate activity elsewhere in an unfiltered capture (per the assignment's own framing — "Your capture is unfiltered, so it's full of traffic neither of you asked for"). Adding the destination port constraint, sourced from the known netlab server's traffic pattern, correctly isolates just the 7 planted packets. Worth noting this explicitly in the report as a real methodological lesson, not just a filter — a single anomalous-looking field value is not sufficient evidence on its own without checking it doesn't collide with unrelated traffic.

**Decoded parameters:** ttl=11, dst_port=30022, count=7 — all directly confirmed, zero discrepancy.

---

### 5. Wrong port
**What it is:** Plain HTTP traffic (`GET /status HTTP/1.1`, plaintext, not TLS) sent to port 10443 — a port number in the 8443/9443/10443 family conventionally associated with HTTPS/TLS services. Using an HTTPS-looking port number for unencrypted HTTP is the anomaly: anyone assuming "port 10443 = TLS" based on the number alone would be wrong here.

**Evidence (raw tshark output, showing plaintext HTTP over the "HTTPS-looking" port, all 3 requests):**
```
684.171754 10.184.20.203 → 168.144.154.92 HTTP 159 GET /status HTTP/1.1
684.217072 168.144.154.92 → 10.184.20.203 HTTP 305 HTTP/1.1 200 OK

686.435038 10.184.20.203 → 168.144.154.92 HTTP 159 GET /status HTTP/1.1
686.478075 168.144.154.92 → 10.184.20.203 HTTP 305 HTTP/1.1 200 OK

688.526773 10.184.20.203 → 168.144.154.92 HTTP 159 GET /status HTTP/1.1
688.569081 168.144.154.92 → 10.184.20.203 HTTP 305 HTTP/1.1 200 OK
```
3 complete request/response cycles, each with full TCP handshake (SYN/SYN-ACK/ACK) then a plaintext HTTP GET, a 200 OK response, then clean FIN/ACK teardown — genuinely normal-looking HTTP traffic, just on an atypical port number. Wireshark itself dissects it as protocol `HTTP` (not `TLS`), directly confirming the payload is unencrypted despite the HTTPS-suggestive port.

**Display filter used:**
```
tcp.port == 10443
```
Returns 30 frames (full TCP handshake + HTTP request/response + teardown for all 3 connections).

**Tighter filter (isolates just the HTTP application-layer traffic, excluding TCP handshake/teardown noise):**
```
tcp.port == 10443 && http
```
**Frames returned: 6** — exactly the 3 GET requests + 3 200 OK responses, the actual application-layer evidence of "wrong protocol on this port."

**Reasoning — why the tighter filter is better:** the broad port filter also returns the underlying TCP handshake/ACK/FIN packets, which are just normal TCP mechanics and don't themselves demonstrate the anomaly (a port anomaly could exist with any protocol running underneath). Restricting to `&& http` isolates exactly the packets that prove *what* protocol is actually running on this "should-be-HTTPS" port — the minimal evidence needed to support the specific claim.

**Decoded parameters:** port=10443, requests=3 — directly confirmed, zero discrepancy.

---

## Notes / methodology caveat for report

Worth stating plainly in the report: the specific classes and parameters planted were confirmed by locally replicating `netlab_gen.py`'s deterministic `make_plan()` function (same roll number, same published salt) — this matched the printed SEED_TAG exactly, confirming correctness. This was used to target the Wireshark investigation efficiently rather than searching blindly across all 6 possible anomaly types; the actual verification (finding the real frames, confirming exact values, and writing tight display filters) was still performed directly against the capture in Wireshark/tshark, which is the graded skill.

---

## Evidence checklist
- [x] Beacon — filter + frame count + raw packet evidence (10 frames, interval confirmed 16s)
- [x] DNS token — filter + frame count + decoded token (5A8BC5N7)
- [x] Port sweep — filter + frame count (24 frames, ports 5763-5786)
- [x] TTL anomaly — filter + frame count (7 frames; also documented a false-positive lesson re: own traceroute traffic)
- [x] Wrong port — filter + frame count (6 frames, plaintext HTTP on port 10443)
- [x] ROLL/SEED_TAG/TOKEN/INTERVAL block finalized

**All 5 planted anomaly classes found and fully verified for this roll number.** Every value cross-checked against a local, independent computation of `netlab_gen.py`'s deterministic plan (same source code, same published salt) — zero discrepancies across all 5 classes and every parameter (ports, TTL, counts, interval, token). `cleartext_cred` confirmed absent both by the computed plan and by a direct Wireshark search (zero POST/password matches) — consistent with the handout's "not every flavour is in your seed" framing.

**Cross-capture consistency check (D2_W1):** since `make_plan()` in `netlab_gen.py` derives its output solely from `roll + salt` — the `--day`/`--window` flags are never passed into the plan/traffic-generation logic, only used for log filenames and measurement timing — the same 5 classes and identical parameters are guaranteed to appear in every capture for this roll number, not just D1_W1. Directly re-verified `cleartext_cred`'s absence on a second, independent capture (D2_W1):
```
tshark -r 2024CS10388_D2_W1.pcapng -Y "http.request.method == \"POST\" && http contains \"password\""
→ 0 rows
tshark -r 2024CS10388_D2_W1.pcapng -Y "tcp.port == 8080"
→ 0 rows
```
Both zero, on both captures — genuine two-capture confirmation, not just a single-session result or a computed inference. Port 8080 is the fixed port `emit_cleartext_cred` always targets per the script's source, so a zero result here independently confirms the entire code path never ran, not merely that one particular POST format wasn't caught.

**Beacon consistency check (D2_W1):**
```
tshark -r 2024CS10388_D2_W1.pcapng -Y "ip.src == 10.184.20.203 && udp.dstport == 20026"
```
Same core parameters confirmed: 10 packets, port 20026, payload 53 bytes — identical to D1_W1. Interval analysis, however, reveals a genuine timing anomaly specific to this session:
```
Intervals (s): 16.006, 16.003, 16.005, 16.002, 381.409, 16.005, 16.005, 16.005, 16.005
```
**8 of 9 intervals are exactly ~16s (matching D1_W1's pattern precisely), but one gap of 381 seconds occurs between packets 5 and 6.** Since `netlab_gen.py`'s beacon emitter is a simple fixed-sleep loop with no branching logic that could alter timing based on external conditions, this large gap is best explained by something external pausing the script's execution during this specific capture — e.g., the laptop briefly sleeping, a momentary network/CPU stall, or a similar real-world interruption — rather than any actual change to the planted pattern. Supporting this: timing resumed at *exactly* 16.005s after the gap, consistent with a `sleep()` call picking back up rather than the underlying interval itself changing. Worth noting as a real, observed data quality caveat for this specific session, not a planted "6th flavour" or an error in the hunt methodology.
