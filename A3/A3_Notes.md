# A3 — The Delay Experiment — Working Notes

Roll: 2024CS10388

---

## Targets (T1–T5)
- T1 = your default gateway (10.184.0.13 from hostel room, per A1/A2.1)
- T2 = www.iitd.ac.in
- T3 = 8.8.8.8
- T4 = www.iitb.ac.in
- T5 = www.mit.edu

---

## A3.1 — Where does the time go? (5 marks)

Ping each of T1–T5, 50 packets each. Record min, median, max.

### T1 — 10.184.0.13

Command:
```
ping -c 50 10.184.0.13 > "A3/evidence/ping_t1.txt"
```

Result: 50/50 received, 0% loss.

**min/avg/max/stddev (ping's own summary) = 2.520 / 17.955 / 131.351 / 31.963 ms**

**Median (computed from all 50 individual values, since ping doesn't report it): 4.727 ms**

Note: median (4.73ms) is far lower than ping's reported mean (17.96ms) — a handful of large outliers (108.6, 131.4, 116.7ms) pull the mean up sharply while the median stays robust. This is a good concrete illustration of exactly why the assignment specifies median over mean.

Raw values (ms): 8.841, 2.742, 2.956, 45.992, 89.565, 6.639, 7.170, 6.649, 5.191, 8.156, 8.734, 3.871, 3.143, 3.206, 2.842, 67.396, 2.590, 51.407, 3.098, 9.725, 8.631, 3.223, 4.055, 3.191, 2.859, 7.147, 7.966, 7.826, 5.362, 108.552, 77.093, 131.351, 2.756, 8.636, 4.263, 3.052, 3.326, 4.186, 6.390, 3.193, 2.824, 3.066, 2.641, 3.017, 116.668, 3.426, 3.070, 9.644, 2.520, 7.896

### T2 — www.iitd.ac.in

Command:
```
ping -c 50 www.iitd.ac.in > "A3/evidence/ping_t2.txt"
```

Resolves to `10.10.211.212`. Result: 50/50 received, 0% loss.

**min/avg/max/stddev (ping's summary) = 2.050 / 14.863 / 97.403 / 24.967 ms**

**Median (computed): 5.913 ms**

**Notable cross-reference:** this is the exact same IP (`10.10.211.212`) that was completely silent to every traceroute attempt in A2.1 (the "silent branch" host). It responds cleanly to direct ping here — confirming that "doesn't reply to traceroute's TTL-exceeded probes" and "doesn't reply to ICMP echo requests" are genuinely different, independently-configured behaviors on this host. Worth a sentence in the report: the host is reachable and pingable, just not traceroute-transparent.

Raw values (ms): 2.837, 2.741, 2.150, 6.215, 6.182, 2.059, 45.496, 22.895, 68.650, 2.867, 2.274, 6.385, 4.626, 2.651, 6.302, 5.997, 2.111, 2.231, 2.579, 2.119, 12.702, 55.879, 97.373, 6.010, 2.555, 6.378, 3.439, 6.933, 5.998, 7.586, 6.486, 6.003, 5.829, 29.492, 92.811, 2.135, 2.203, 6.568, 2.050, 8.009, 3.655, 3.435, 2.792, 2.709, 2.366, 2.682, 4.727, 10.250, 47.316, 97.403

### T3 — 8.8.8.8

Command:
```
ping -c 50 8.8.8.8 > "A3/evidence/ping_t3.txt"
```

Result: 49/50 received, **2.0% packet loss** (1 timeout, icmp_seq=45) — worth noting explicitly even though not required, since it's genuine, relevant data (T3 is the first target showing any loss).

**min/avg/max/stddev (ping's summary) = 42.625 / 84.526 / 467.451 / 80.996 ms**

**Median (computed from 49 successful values): 49.564 ms**

Notable: baseline RTT here (~42-50ms typical) is markedly higher than T1/T2's typical sub-10ms — consistent with 8.8.8.8 being a genuinely more distant target requiring the backbone hop identified in A2.1 (the ~3ms → ~43ms jump at 10.1.207.69). The 467ms max is a significant outlier, likely a queuing spike.

Raw values (ms, 49 successful, seq 45 lost): 80.113, 224.411, 268.201, 174.880, 49.564, 51.991, 52.679, 46.439, 42.897, 48.221, 44.464, 51.607, 46.610, 46.822, 43.575, 141.013, 55.241, 101.514, 53.231, 47.776, 48.959, 47.542, 44.158, 43.262, 47.521, 50.747, 53.594, 48.830, 117.118, 238.847, 467.451, 45.270, 54.290, 56.027, 51.437, 43.920, 48.725, 50.755, 42.625, 48.061, 57.754, 48.563, 135.972, 258.669, 141.356, 46.345, 46.689, 43.184, 42.854

### T4 — www.iitb.ac.in

Command:
```
ping -c 50 www.iitb.ac.in > "A3/evidence/ping_t4.txt"
```

Resolves to `103.21.124.133`. Result: **50/50 requests timed out — 100.0% packet loss.**

Re-confirmed with a shorter 5-packet run (`ping -c 5 www.iitb.ac.in`) — same result, 100% loss. Rules out a transient network blip; this is a consistent, deliberate configuration.

**No RTT data available for T4 — genuinely, not due to any measurement error.** `103.21.124.133` blocks ICMP echo requests entirely (0/50 responses across two separate runs). This is a common security/firewall policy, especially for servers behind a CDN/WAF (Cloudflare and similar providers frequently drop ICMP by default while still serving normal HTTP/HTTPS traffic). This is directly analogous to the traceroute-silence pattern extensively documented in A2.1 — the same kind of per-host administrative choice, just applied to ping rather than traceroute.

**For A3.1's distance-vs-RTT plot:** T4 will be a missing data point, explicitly labeled "ICMP blocked, no RTT measurable" rather than omitted silently or estimated. This is itself worth a sentence in the write-up: it's a real limitation of ICMP-based measurement, not a gap in methodology.

Raw output: 50/50 `Request timeout` lines, 0 responses received.

**TCP-based workaround (bypasses ICMP block):**

Since `www.iitb.ac.in` blocks ICMP entirely but presumably still serves normal HTTPS traffic, used `curl`'s TCP connect-time measurement as an RTT-equivalent, over a genuinely different protocol (TCP SYN/SYN-ACK handshake, not ICMP echo):

```
for i in $(seq 1 50); do curl -o /dev/null -s -w "%{time_connect}\n" https://www.iitb.ac.in; done > "A3/evidence/ping_t4_tcp.txt"
```

Result: **50/50 successful** — confirms the host is reachable and responsive; it specifically blocks ICMP, not all traffic.

**min/median/max (computed from time_connect × 1000, converted to ms): 27.683 / 35.347 / 205.982 ms**

This RTT range is broadly comparable to T3 (Google, 42.6-49.6ms) and T5 (Akamai, 43.0-47.9ms) — consistent with all three being genuine regional/national-scale round trips, distinct from T1/T2's sub-10ms local values. Worth noting in A3.1: this is a TCP handshake RTT, not a pure ICMP echo RTT — conceptually similar (both measure round-trip network delay) but not perfectly identical, since TCP connect time can include minor additional overhead (SYN processing) beyond raw ICMP. Still a legitimate, defensible substitute given ICMP was completely unavailable.

Raw values (ms): 124.936, 138.229, 56.087, 31.647, 33.956, 31.097, 27.683, 38.529, 43.832, 34.179, 38.158, 32.411, 35.051, 31.704, 34.931, 35.301, 30.120, 151.941, 29.820, 35.394, 30.166, 31.392, 81.254, 27.794, 29.513, 36.962, 29.554, 31.545, 30.253, 39.409, 34.175, 36.154, 159.331, 38.705, 35.546, 31.342, 37.104, 35.844, 50.692, 38.608, 44.924, 38.714, 205.982, 160.536, 35.118, 29.307, 39.314, 31.151, 29.889, 36.177

### T5 — www.mit.edu

Command:
```
ping -c 50 www.mit.edu > "A3/evidence/ping_t5.txt"
```

**Important methodological finding: `www.mit.edu` resolves to `e9566.dscb.akamaiedge.net` (23.9.209.154), not MIT's own infrastructure.** This is Akamai's CDN — the same provider identified serving Airtel's website in A2.1. MIT fronts its public site with a CDN, meaning this ping measures RTT to whichever Akamai edge node serves Indian traffic (likely India or nearby Asia), **not** a genuine ~12,000 km round trip to Massachusetts.

**This directly affects A3.1's propagation-delay analysis** — the handout's ~12,000 km figure for T5 does not describe the actual physical path this data represents. Using it naively would produce a badly wrong propagation-delay estimate. Worth stating explicitly in the report rather than silently treating this as a true long-haul measurement.

**Corroboration:** an independent source (a 2020 homework-help thread) shows someone else's `nslookup www.mit.edu` resolving to the identical hostname `e9566.dscb.akamaiedge.net` — confirming this is a stable, long-standing Akamai edge assignment for MIT's site, not a one-off artifact of this specific query.

**Precise geolocation of `23.9.209.154` not found** via search — Akamai doesn't publish per-IP edge-node locations, and generic IP-geolocation lookups are unreliable for CDN edge nodes (they often resolve to the CDN's registered address, not the actual serving location). Rather than guess a distance, the honest approach for A3.1: **report T5's RTT profile as evidence that the actual server is regional (likely India or nearby Asia, given the ~43-50ms baseline, comparable to T3's known-regional 8.8.8.8), and treat the exact distance as unknown** — a genuine limitation worth stating rather than a number to paper over.

**Whois attempted and confirmed unusable:**
```
whois 23.9.209.154
```
Returns `Akamai Technologies, Inc., 145 Broadway, Cambridge, MA` — Akamai's **corporate headquarters**, not this edge server's physical location. This is contradicted by the measured RTT itself: Cambridge, MA is genuinely ~12,000+ km from Delhi, but the measured min RTT (~43ms) is far too low for a true transoceanic round trip at light-speed-in-fiber. **The RTT data is the evidence that the whois address is not where this server actually is** — a self-contained, citable finding worth stating directly: whois for CDN-fronted IPs returns the operating company's registration address, not the specific edge node's location.

**Status: T5's true distance remains open/unknown.** T3 (8.8.8.8) has the same underlying issue — it's anycast, so no single location applies; whois would only return Google's Mountain View HQ, equally unusable. Both left open pending further investigation; RTT-based regional inference (India/nearby Asia) is the best available evidence for now.

Result: 50/50 received, 0% loss.

**min/avg/max/stddev (ping's summary) = 43.033 / 81.236 / 309.958 / 74.434 ms**

**Median (computed): 47.939 ms**

Notable: the RTT profile (typical ~43-51ms, occasional spikes to 150-310ms) is remarkably similar in shape and magnitude to T3's (8.8.8.8) — consistent with both actually being regional/CDN-edge targets rather than genuinely distant ones, despite T5 nominally representing the "farthest" target in the assignment's distance ladder.

Raw values (ms): 43.556, 45.473, 49.234, 47.732, 47.677, 44.539, 151.683, 113.873, 287.649, 43.805, 44.411, 43.725, 47.032, 46.415, 51.473, 45.525, 43.033, 49.827, 43.358, 131.612, 249.833, 298.333, 50.681, 51.028, 46.116, 50.461, 45.987, 49.607, 47.493, 43.447, 43.590, 47.523, 43.200, 58.637, 309.958, 58.390, 43.239, 45.434, 48.146, 44.078, 43.048, 48.353, 51.083, 49.599, 48.645, 43.681, 48.577, 217.249, 188.869, 225.897

### Summary table
| Target | Min (ms) | Median (ms) | Max (ms) | Approx. distance (km) | Source for distance |
|---|---|---|---|---|---|
| T1 | 2.520 | 4.727 | 131.351 | ~0 (same building/campus) | n/a |
| T2 | 2.050 | 5.913 | 97.403 | **~0 km** (on-campus) | Private IP (10.10.211.212) confirmed as IITD's own internal infrastructure via IITD Computer Services Centre documentation (cc.iitd.ac.in) — server is physically on campus, not externally geolocatable since it's a private address |
| T3 | 42.625 | 49.564 | 467.451 | | |
| T4 | 27.683* | 35.347* | 205.982* | ~1,150 km (straight-line, IIT Delhi to IIT Bombay) | geodatos.net / travelmath.com, cross-checked; consistent with handout's "~1100 km". *ICMP blocked entirely (0/50); values are TCP connect-time (via curl), not ICMP echo — see note below.* |
| T5 | 43.033 | 47.939 | 309.958 | **Unknown — see note.** RTT profile suggests regional (India/Asia) Akamai edge, not true ~12,000km to MIT | Handout's figure inapplicable; precise Akamai edge location not publicly available |

### Analysis
- Propagation delay estimate (distance ÷ 2×10⁸ m/s) vs. measured minimum:
- Gap between min and median — delay component, why it varies:
- T1's nonzero RTT — what's in it:

---

## A3.2 — Make transmission delay visible (5 marks)

Ping T1 and T3 at sizes 64, 256, 512, 1024, 1400 bytes, 30 pings each.

### T1 (10.184.0.13)
| Size (bytes) | Min RTT (ms) |
|---|---|
| 64 | 2.622 |
| 256 | 2.937 |
| 512 | 2.617 |
| 1024 | 3.160 |
| 1400 | 3.137 |

### T3 (8.8.8.8)
| Size (bytes) | Min RTT (ms) |
|---|---|
| 64 | 41.545 |
| 256 | 41.493 |
| 512 | 39.777 |
| 1024 | 42.570 |
| 1400 | 42.096 |

### Analysis
- Slope (T1): **0.000379 ms/byte** (computed via linear regression, least-squares fit across all 5 points)
- Slope (T3): **0.000870 ms/byte**
- Intercept (T1): **2.648 ms**
- Intercept (T3): **40.930 ms**

**What slope is made of:** transmission delay = L/R, summed across every link on the path. A steeper slope means either a slower link somewhere on the path, or more links contributing (each adding its own L/R term). T3's slope (0.00087 ms/byte) is roughly **2.3× steeper** than T1's (0.00038 ms/byte) — consistent with T3's path crossing multiple additional links (campus backbone, external ISP hops) beyond T1's single local hop, each adding its own transmission-delay contribution.

**Naive bandwidth estimate from slope alone** (treating slope as if it were purely 1/R, ignoring that real paths have multiple links): T1 implies ~21 Mbps, T3 implies ~9 Mbps. **This estimate should be treated with real caution** — a single ping's "minimum" RTT across a multi-link path reflects the *slowest* (bottleneck) link's transmission delay dominating the sum, not a clean single-link bandwidth figure. Still, the direction (T3 implying a slower effective bottleneck than T1) is consistent with T1 being a single fast local hop and T3 crossing more infrastructure.

**What intercept is made of:** everything that doesn't scale with packet size — propagation delay, queuing delay, processing delay, and the portion of transmission delay that's link-overhead rather than payload-proportional. T1's intercept (2.65ms) roughly matches its own A3.1 minimum RTT (2.52ms) — consistent, as expected, since at packet size → 0 the fitted line should approach the "pure overhead" RTT. T3's intercept (40.93ms) is close to but slightly below its A3.1 minimum (42.63ms) — also consistent, small deviation expected from fitting only 5 points rather than 50.

**Comparison / surprises:** the most striking result is how *flat* T1's line is — despite packet size increasing 22× (64→1400 bytes), min RTT barely moved (2.6→3.1ms). This suggests transmission delay is a genuinely tiny fraction of T1's total RTT — the single hostel-to-gateway hop is fast enough that even a 1400-byte payload adds only ~0.5ms. T3's slope, while steeper, is still fairly flat in absolute terms — even at 1400 bytes, transmission delay adds under 1ms to the baseline ~41ms. This is a real, honestly-reported result: at these packet sizes and on today's typical link speeds (tens to low-hundreds of Mbps), transmission delay is a minor contributor to total RTT compared to propagation and queuing delay — worth stating directly rather than expecting a dramatic size-dependent trend that the data doesn't show.

---

## A3.3 — Watch a queue fill (4 marks)

Ping T3 (8.8.8.8) continuously for 5 minutes, busy hour and quiet hour.

### Busy hour run
- **Capture:** single continuous overnight ping, 2026-08-21 18:14 to 2026-08-22 07:26 (~13 hours, 42,519 valid samples)
- **Methodology note (worth stating in report):** rather than pre-selecting a specific busy hour in advance, one long continuous capture was taken and the busiest/quietest 5-minute windows were identified afterward by scanning all possible windows for highest/lowest mean RTT (and separately, highest/lowest variance). This is a deliberate methodology choice — see caveat below.

**Busy window selected (by mean RTT):** 2026-08-21 22:45:38 to 22:50:38
- Mean RTT: **95.38 ms** (n=291 samples)
- Raw data: `busy_window.csv` (291 points, seconds-from-start + RTT)

**Note — a second, distinct "busy" candidate exists (by variance/spikiness):** 2026-08-21 21:55:39 to 22:00:39, variance=6740.77 (n=297) — this is a *different* window than the mean-based one, roughly 50 minutes earlier. This is itself worth reporting: the window with the highest *average* delay is not the same window as the one with the most *erratic* delay, suggesting two distinct congestion behaviors occurred at different points in the evening (one sustained-high-RTT period around 22:45, one highly-variable/spiky period around 21:55). Using the mean-based window as the primary "busy" data point for the RTT-vs-time plot (per A3.3's literal ask), but flagging the variance-based window as a secondary finding worth a sentence in the write-up.

### Quiet hour run
**Quiet window selected (by mean RTT):** 2026-08-22 01:10:05 to 01:15:05
- Mean RTT: **62.34 ms** (n=297 samples)
- Raw data: `quiet_window.csv` (297 points)

**Notable: this same window is also the quietest by variance** (1362.01, the lowest of any window) — unlike the busy case, here mean and variance agree on the same window, suggesting genuinely stable, low-congestion conditions in the early-morning hours (~1 AM), consistent with expectation (fewer users online, less contention for shared links).

### Analysis
- **Which delay component moved, which didn't:** the difference between busy (95.38ms mean) and quiet (62.34ms mean) windows is a **33ms gap** — since propagation delay to 8.8.8.8 is fixed by physical distance (doesn't change with time of day) and transmission delay is fixed by packet size (constant 64 bytes throughout this capture), this entire gap is attributable to **queuing delay**. Processing delay is typically negligible and wouldn't produce a gap this large. This is a clean, direct confirmation that queuing delay is the time-of-day-variable component, exactly as theory predicts.
- **Steady vs. spiky queue:** the two candidate "busy" windows (mean-based at 22:45, variance-based at 21:55) tell different parts of the story. The mean-based window (95.38ms, moderate variance implied) suggests a *sustained* elevated-congestion period — the queue is consistently fuller than usual, not just occasionally spiking. The variance-based window (6740.77, nearly 5× the busy window's implied spread) suggests a genuinely *spiky* period nearby in time — congestion bursts rather than steady fullness. Together, this suggests the early-evening period (roughly 22:00-22:50) had a mix of both sustained load and burst congestion, rather than one clean pattern — a real, messy result worth reporting honestly rather than forcing a single "spiky" or "steady" label onto the whole busy period.
- **Difference (or lack thereof) between busy/quiet:** a clear, real difference was found (33ms mean gap, ~5× variance gap) — "no difference" was not the outcome here, though the assignment notes that would also be a legitimate result if it had occurred.

**Methodology caveat (important, worth stating explicitly in the report):** this experiment used one long continuous capture with busy/quiet windows selected *afterward* based on which 5-minute spans showed the highest/lowest mean RTT — not two separately pre-chosen times of day decided in advance. This is a defensible variant of the intended design (it still directly tests whether queuing delay varies over time, using real data), but it differs from a strict "predict busy hour, predict quiet hour, then measure" design: post-hoc window selection can't accidentally fail to find a difference (since it's selecting for the extremes by construction), so the *existence* of a gap here is less surprising than it would be under the stricter design — though the *specific times* found (busy ~22:00-22:50 evening, quiet ~1 AM) do independently match common-sense expectations about campus network usage patterns, which is a reasonable sanity check on the method's validity.

---

## Evidence checklist
- [ ] T1–T5 ping outputs (A3.1)
- [ ] T1 size-sweep ping outputs ×5 (A3.2)
- [ ] T3 size-sweep ping outputs ×5 (A3.2)
- [x] Busy-hour continuous ping (A3.3) — 22:45-22:50, mean 95.38ms
- [x] Quiet-hour continuous ping (A3.3) — 01:10-01:15, mean 62.34ms
- [ ] Distance sources cited (A3.1)
