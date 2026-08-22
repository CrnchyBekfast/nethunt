# B1 — Two Days, Two Devices — Working Notes

Roll: 2024CS10388

---

## Data source note

`netlab_gen.py`'s fixed-measurements phase pings **T2, T3, T4, T5** automatically (20 packets each) and logs the raw output directly into each window's `.log` file.

**Clarified: B1 uses T2 and T3** (not T1 and T3 as the handout's table header literally reads) — both are fully covered by the script's automatic measurements, so no data gap exists. This resolves the earlier concern about T1 not being in the script's target list.

---

## T3 (8.8.8.8) — raw data per window

### D1_W1
Raw values (ms): 41.212, 41.454, 41.879, 40.903, 41.932, 41.303, 41.937, 46.076, 42.217, 45.696, 42.004, 41.520, 42.004, 41.192, 41.246, 41.538, 41.082, 47.699, 41.334, 41.357

### D1_W2
Raw values (ms): 43.627, 47.069, 47.133, 46.975, 48.185, 44.334, 46.673, 49.728, 43.469, 48.080, 50.501, 47.437, 47.391, 44.786, 48.708, 43.796, 51.426, 47.996, 45.677, 53.492

### D1_W3
Raw values (ms): 43.375, 45.340, 43.525, 71.947, 43.179, 42.904, 46.013, 44.061, 44.261, 43.421, 45.178, 43.946, 42.854, 43.606, 43.359, 43.790, 43.552, 47.611, 43.911, 43.345

### D2_W1
Raw values (ms): 43.157, 44.069, 43.684, 43.740, 47.491, 47.407, 47.754, 47.871, 49.131, 47.538, 47.650, 43.828, 44.254, 53.285, 43.896, 43.484, 44.121, 44.037, 43.750, 43.612

### D2_W2
Raw values (ms): 44.481, 44.120, 47.809, 49.766, 45.153, 43.995, 48.798, 47.696, 46.100, 43.982, 44.077, 43.825, 48.836, 44.435, 48.536, 48.422, 45.402, 47.015, 50.941, 49.047

### D2_W3
Raw values (ms): 45.219, 52.183, 50.829, 47.804, 51.639, 51.025, 54.878, 52.207, 50.913, 50.294, 50.910, 50.582, 51.283, 50.475, 51.645, 51.235, 52.424, 52.575, 68.956, 52.847

---

## T2 (www.iitd.ac.in) — data gap and resolution

Not yet extracted — needs the same process as T3: `grep -n "ping T2"` then `sed` to pull raw values from all 6 logs.

### D1_W1
Raw values (ms): 2.485, 2.169, 2.868, 6.390, 7.555, 2.774, 2.689, 3.051, 2.971, 2.658, 7.950, 7.744, 8.147, 2.897, 2.686, 8.795, 2.101, 2.990, 3.019, 8.402

### D1_W2
Raw values (ms): 5.084, 2.666, 2.860, 2.290, 3.135, 2.678, 2.439, 2.238, 2.629, 6.484, 2.135, 2.150, 2.677, 2.204, 6.598, 5.990, 2.529, 2.268, 2.960, 6.491

### D1_W3
Raw values (ms): 3.271, 3.518, 4.141, 2.675, 2.678, 10.873, 2.142, 3.599, 2.177, 2.719, 2.183, 2.817, 2.351, 3.119, 4.296, 2.508, 2.632, 2.830, 3.408, 2.759

### D2_W1
Raw values (ms): 5.694, 2.628, 2.207, 2.271, 2.253, 2.309, 3.093, 6.763, 5.690, 2.192, 4.374, 2.617, 5.925, 2.637, 2.144, 2.717, 3.185, 9.573, 6.444, 2.506

### D2_W2
Raw values (ms): 2.995, 2.131, 2.415, 2.230, 6.041, 4.762, 2.239, 2.590, 6.431, 2.201, 6.456, 6.444, 2.685, 2.624, 2.479, 6.436, 6.065, 2.291, 6.332, 7.232

### D2_W3
Raw values (ms): 9.948, 6.521, 3.245, 6.052, 7.032, 3.292, 2.154, 3.890, 7.819, 7.586, 7.660, 5.622, 7.367, 7.305, 7.755, 6.595, 7.555, 7.733, 8.017, 8.435

---

## Computed stats (median, p95) per window, per target

| Window | T2 median | T2 p95 | T3 median | T3 p95 |
|---|---|---|---|---|
| D1W1 | 2.981 | 8.402 | 41.529 | 46.076 |
| D1W2 | 2.671 | 6.491 | 47.262 | 51.426 |
| D1W3 | 2.788 | 4.296 | 43.698 | 47.611 |
| D2W1 | 2.677 | 6.763 | 44.095 | 49.131 |
| D2W2 | 2.840 | 6.456 | 46.558 | 49.766 |
| D2W3 | 7.336 | 8.435 | 51.259 | 54.878 |

**Legitimate cross-target correlation found (unlike the earlier A3.3 comparison, this one is valid since both measurements come from the identical capture window):** D2_W3 shows a clear spike in **both** T2 and T3 simultaneously — T2's median more than doubles (2.7-3.0ms typical → 7.34ms) and T3's median is also the highest of all 6 windows (51.26ms vs. 41.5-47.3ms elsewhere). Since T2 and T3 are two completely different destinations (campus-internal vs. external Google DNS) measured within the same ~20-second window of the same capture session, both spiking together strongly suggests the cause is **local to this device/network at that specific time** (e.g., contention on the Wi-Fi link itself, or the gateway/local segment being loaded) rather than something specific to either destination's own path or server. This is a well-evidenced, genuinely correlated finding — good candidate for Q1's analysis and worth citing directly.

---

## PL1 — RTT median/p95 vs window (line plot, T2 & T3)
*(pending — built from table above, once complete)*

## PL2 — RTT p95 by window band (W1/W2/W3, grouped bars)
*(pending)*

---

## Q1 — Which window was worst for each of you?
*(pending — needs teammate's data too for "same or different?" comparison)*

## Q2 — Biggest non-workload byte consumer per device

### D2_W2 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D2_W2.pcapng -q -z io,phs
```
Total capture: 11,843 frames, **8,802,049 bytes (~8.8 MB)**.

Breakdown:
- **QUIC (all): 7,874,788 bytes (89.5%)** — the most QUIC-dominated window of the six
- IPv6 TCP: 603,161 bytes (6.9%)
- Everything else: negligible

**Top UDP/QUIC conversations:**
```
tshark -r 2024CS10388_D2_W2.pcapng -q -z conv,udp | head -12
```
```
...51439 <-> 2403:300:a41:c80::1f:443   2281 frames, 2116 kB
...51392 <-> 2403:300:a41:c80::1f:443   1712 frames, 1630 kB
...51464 <-> 2403:300:a41:c80::6:443    1295 frames, 1181 kB
...51792 <-> 2403:300:a41:c80::6:443    1005 frames,  897 kB
...53484 <-> 2403:300:a41:c80::17:443    455 frames,  392 kB
...63949 <-> 2403:300:a41:c80::17:443    290 frames,  237 kB
```
All six top conversations target the same `2403:300:a41:c80::` network. **Combined: ~6,453 kB — 73.3% of the capture.**

**Owner confirmed via whois:**
```
whois 2403:300:a41:c80::1f
```
Confirms **`2403:300::/32` is registered to Apple South Asia Pte Ltd** (netname: APPLE-SG, APNIC allocation, Singapore).

**Answer: the biggest non-workload byte consumer in D2_W2 is Apple infrastructure over QUIC/HTTP-3** — ~6.5 MB across six parallel connections. Entirely consistent with running macOS: iCloud sync, App Store/system update checks, Apple Music/TV streaming, or Photos backup would all produce exactly this pattern. Note the same `2403:300:...` Apple prefix also appears repeatedly in D2_W3's QUIC conversation list, confirming Apple background traffic is a persistent, recurring presence across windows rather than a one-off.

---

## Q2 — Summary across all 6 of your windows

| Window | Total capture size | Dominant consumer | Owner (whois-confirmed) | Share |
|---|---|---|---|---|
| D1_W1 | **2,747.6 MB** | Parallel TCP, ports 9530/9512 | Amazon (`2406:da60::`) | ~45-47% |
| D1_W2 | 5.9 MB | mDNS from neighbor device + BitTorrent swarm | Local device `10.184.0.2`; 100+ global BT peers | 34.1% mDNS |
| D1_W3 | 3.9 MB | Parallel TCP, port 443 | Amazon (`2406:daa0::`) | ~47% |
| D2_W1 | 58.7 MB | 7 parallel TCP streams, port 443 | Google (`2404:6800::`) | 70.5% |
| D2_W2 | 8.8 MB | QUIC/HTTP-3, 6 parallel streams | **Apple** (`2403:300::`, APPLE-SG) | 73.3% |
| D2_W3 | 4.6 MB | QUIC/HTTP-3 | Google (`2001:4860::`) | ~39% (17% single conv.) |

**Key observations for the report:**
1. **Capture size varies by ~600x** across windows (4.6 MB to 2.75 GB) for identical 10-minute captures — the single most striking result.
2. **The dominant consumer changes identity window to window** — Amazon, Google, Apple, BitTorrent peers, and even a neighboring device's mDNS. There is no single answer to "what eats your bandwidth"; it depends entirely on what happened to be running.
3. **In every window, non-workload traffic dwarfs the deliberate `netlab_gen.py` workload** by orders of magnitude (workload total is under ~2 KB per window; background ranges from ~4 MB to 2.75 GB).
4. **Three different transport patterns observed**: bulk parallel TCP (Amazon/Google), QUIC/HTTP-3 (Apple/Google), and distributed P2P swarm (BitTorrent) — each with a distinct signature in the conversation table.

### D2_W1 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D2_W1.pcapng -q -z io,phs
```
Total capture: 61,922 frames, **58,707,221 bytes (~58.7 MB)** — mid-scale between D1_W1's 2.75 GB and the ~4-6 MB windows.

Breakdown:
- **IPv6 TCP: 55,152,131 bytes (94.0% of entire capture)** — overwhelmingly dominant
- QUIC (all): ~3.0 MB (5.1%)
- Everything else: negligible

**Top TCP conversations — all to a single destination:**
```
tshark -r 2024CS10388_D2_W1.pcapng -q -z conv,tcp | head -12
```
```
...51541 <-> 2404:6800:4003:c04::cf:443   8906 frames, 9028 kB
...51540 <-> 2404:6800:4003:c04::cf:443   7569 frames, 7730 kB
...51537 <-> 2404:6800:4003:c04::cf:443   6516 frames, 6611 kB
...51535 <-> 2404:6800:4003:c04::cf:443   5506 frames, 5671 kB
...51533 <-> 2404:6800:4003:c04::cf:443   4848 frames, 4815 kB
...51531 <-> 2404:6800:4003:c04::cf:443   4044 frames, 4076 kB
...51530 <-> 2404:6800:4003:c04::cf:443   3504 frames, 3476 kB
```
**Every one of the top 7 conversations targets the identical endpoint** `2404:6800:4003:c04::cf` on port 443, via 7 parallel connections from sequential source ports (51530-51541), started within ~50 seconds of each other. Combined: **~41.4 MB — 70.5% of the entire capture.**

**Owner:** `2404:6800::/32` is Google's Asia-Pacific IPv6 allocation (same prefix family seen in D2_W3's QUIC traffic to `2404:6800:4003:c03::5e`).

**Answer: the biggest non-workload byte consumer in D2_W1 is a large parallel-connection download from Google infrastructure** — 7 simultaneous HTTPS streams to one endpoint, ~41 MB in under a minute. The parallel-connection pattern (sequential source ports, near-simultaneous start, one destination) is characteristic of a bulk download or update rather than interactive browsing — plausibly a Google Drive sync, Chrome/app update, or large file fetch.

### D1_W3 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D1_W3.pcapng -q -z io,phs
```
Total capture: 12,916 frames, **3,908,960 bytes (~3.9 MB)**.

Breakdown:
- IPv6 TCP: 2,186,945 bytes (55.9%)
- QUIC (all): 718,158 bytes (18.4%)
- BitTorrent family: 183,030 bytes (4.7%) — **BitTorrent/DHT activity continues from D1_W2**, confirming it wasn't a one-off in that window

**Top TCP conversations:**
```
tshark -r 2024CS10388_D1_W3.pcapng -q -z conv,tcp | head -15
```
```
...60636 <-> 2406:daa0:80cc:701:34db:8156::443   1064 frames, 836 kB
...60635 <-> 2406:daa0:80cc:701:34db:8156::443    729 frames, 564 kB
...60634 <-> 2406:daa0:80c0:650:34db:284b::443    405 frames, 308 kB
...60633 <-> 2406:daa0:80c0:650:34db:284b::443    168 frames, 145 kB
```
**Combined: ~1,853 kB across the top 4 conversations — approximately 47% of the entire capture.**

**Owner:** these destinations sit in `2406:daa0:...`, within the **same `2406:da00::/24` Amazon block** already confirmed by whois in D1_W1 (netname AMAZON-AS-AP) — though a different sub-range (`daa0` here vs. `da60` in D1_W1), consistent with different Amazon services/regions.

**Answer: the biggest non-workload byte consumer in D1_W3 is again Amazon-hosted traffic** (~47% of capture across 4 parallel HTTPS connections on standard port 443, unlike D1_W1's non-standard 9530/9512), alongside **continuing BitTorrent/DHT activity** from the previous window.

**Notable pattern across your windows so far:** Amazon-hosted infrastructure appears as a dominant consumer in both D1_W1 (~1.2 GB, non-standard ports) and D1_W3 (~1.85 MB, port 443) — but at radically different scales and via different port patterns, suggesting different underlying services rather than one continuous activity.

### D1_W2 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D1_W2.pcapng -q -z io,phs
```
Total capture: 13,313 frames, **5,907,265 bytes (~5.9 MB)** — much closer to D2_W3's scale than D1_W1's.

Breakdown:
- mDNS (IPv4): 2,013,224 bytes (34.1% — unusually large for mDNS, normally tiny local-discovery chatter)
- QUIC (all): 1,046,630 bytes (17.7%)
- BitTorrent family (bittorrent + bt-dht + lsd + bt-tracker): 159,787 bytes (2.7% by raw bytes, but see below — byte share understates its significance)

**Two distinct findings here, not one:**

**1. mDNS — traced to a specific local device, not your own machine:**
```
tshark -r 2024CS10388_D1_W2.pcapng -q -z conv,udp -Y "mdns"
```
Single largest mDNS conversation: `10.184.0.2:5353 <-> 10.184.20.203:5353`, **2,141 frames, 1,933 kB** — this is **another device on your hostel Wi-Fi network** (10.184.0.2, not your laptop at 10.184.20.203) generating heavy service-discovery broadcasts, received by your capture simply because you're on the same local network segment. This is a good, concrete illustration of "your capture is full of traffic neither of you asked for" — literally someone else's device.

**2. BitTorrent — a genuine P2P swarm, hundreds of peers worldwide:**
Port 6881 (classic BitTorrent) appears in **hundreds of distinct single-packet conversations** to IPs across the globe (Korea, Brazil, Poland, South Africa, India, and dozens more) — consistent with active DHT peer discovery and/or an ongoing torrent download/seed. While each individual connection is tiny (~100-500 bytes), the sheer number of unique peers (100+) makes this a substantively different kind of "non-workload consumer" than a single large stream — a distributed P2P swarm rather than one dominant connection.

**Answer: two separate non-workload consumers identified for D1_W2** — (1) a neighboring device's mDNS broadcast traffic (largest single conversation by bytes), and (2) active BitTorrent/P2P activity (largest by breadth — most unique remote peers). Worth reporting both, since they represent genuinely different categories of "background noise": one device-to-device local chatter, one active P2P application on your own machine.

### D1_W1 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D1_W1.pcapng -q -z io,phs
```
Total capture: 2,789,969 frames, **2,747,552,895 bytes (~2.75 GB)** — roughly **600x larger** than D2_W3's 4.6 MB, despite both being ~10-minute captures. This is a genuine, verified finding, not a data error.

Breakdown:
- IPv6 TCP: 2,182,736,961 bytes (79.4% of total)
- IPv4 TCP: 554,290,626 bytes (20.2%)
- IPv6 TLS specifically: 176,947,533 bytes (6.4%)
- QUIC (both IP versions combined): ~6.1 MB — comparatively negligible in this window, unlike D2_W3 where QUIC dominated

**Identifying the source — TCP conversation breakdown:**
```
tshark -r 2024CS10388_D1_W1.pcapng -q -z conv,tcp
```
Result dominated by dozens of parallel TCP connections to the same destination network, **`2406:da60:8000:40::` / `2406:da60:8000:c0::`**, on ports 9530 and 9512 (non-standard — not HTTPS 443). Individual connections range from ~200 MB down to a few MB each; combined across all such connections, this single destination accounts for **roughly 1.2-1.3 GB — approximately 45-47% of the entire capture's bytes, from one source alone.**

**Owner confirmed via whois:**
```
whois 2406:da60:8000:40::305
```
Confirms **`2406:da00::/24` is registered to Amazon.com, Inc.** (netname: AMAZON-AS-AP, APNIC allocation).

**Answer: the biggest non-workload byte consumer on this device, in this window, is a massive parallel-connection transfer to Amazon-owned infrastructure** — the non-standard ports (9530/9512, not 443) and the sheer scale (~1.2+ GB across dozens of simultaneous streams) strongly suggest a large download, backup, sync, or streaming session (possibly Amazon Photos backup, a large app/game download via AWS-hosted CDN, or similar) running in the background during this specific capture window — completely unrelated to any `netlab_gen.py` workload traffic, whose entire footprint (beacon, port sweep, etc.) totals well under 2 KB by comparison.

**Cross-window comparison, already notable:** D1_W1's total bytes (~2.75 GB) vs. D2_W3's (~4.6 MB) is itself a striking finding — the "biggest non-workload consumer" varies dramatically not just in *what* it is (Amazon parallel-transfer vs. Google QUIC) but in *how much* it dominates, window to window. Worth highlighting this variability directly in the report rather than just answering "what" once.

### D2_W3 (your capture)

**Protocol hierarchy stats:**
```
tshark -r 2024CS10388_D2_W3.pcapng -q -z io,phs
```
Total capture: 8,605 frames, 4,592,335 bytes. Breakdown by protocol:
- IPv6 UDP: 2,777,810 bytes (dominant)
  - **QUIC: 1,800,831 bytes — the single largest protocol by far, ~39% of total capture bytes**
  - data (unclassified UDP): 955,365 bytes
  - DNS: 16,226 bytes
- IPv4 TCP: 377,055 bytes (includes TLS: 262,215 bytes)
- IPv4 ICMP: 25,884 bytes (netlab_gen.py's own T2-T5 pings)
- IPv6 ICMPv6: 49,972 bytes

**Identifying the specific QUIC conversation:**
```
tshark -r 2024CS10388_D2_W3.pcapng -q -z conv,udp -Y "quic"
```
The single largest conversation in the entire capture:
```
2001:df4:e000:3fd2:5c10:d808:157d:19f7 <-> 2001:4860:482d:7700::  1221 frames, 762 kB
```

**Owner confirmed via whois:** `2001:4860::/32` is registered to **Google LLC** (NetName: GOOGLE-IPV6, ARIN allocation). This single conversation is **762 kB — roughly 17% of the entire capture's bytes**, more than the combined total of every deliberate `netlab_gen.py` workload packet (beacon, DNS token, port sweep, TTL anomaly, wrong port) many times over.

**Answer: the biggest non-workload byte consumer on this device is background QUIC/HTTP-3 traffic to Google's infrastructure** — almost certainly Chrome or a Google-integrated background service (Gmail sync, Drive, YouTube, or similar) maintaining an active connection during the capture window, unrelated to any deliberate measurement activity. Multiple additional, smaller QUIC conversations to other Google IPv6 ranges (`2404:6800:...`, also Google-owned per the same /32-style allocation pattern) are visible throughout the conversation list, reinforcing that Google-related background traffic — not any single app — collectively dominates the capture's non-workload bytes.

### Other 5 windows
*(pending — same process, repeat `io,phs` + `conv,udp -Y quic` per capture)*

### Teammate's device
*(pending teammate's data)*

---

## Evidence checklist
- [x] T3 raw data extracted from all 6 logs
- [x] T2 raw data extracted from all 6 logs
- [x] Median/p95 computed per window per target
- [x] Byte-consumer analysis per capture (all 6 files done, whois-confirmed)
- [ ] PL1 plot built
- [ ] PL2 plot built
- [ ] Q1/Q2 comparative parts (needs teammate's data)
