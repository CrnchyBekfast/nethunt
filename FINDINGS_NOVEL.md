# Novel findings — supplementary investigation, 2026-08-20/21

Session run from **WB-05, Girnar** (Wi-Fi, SSID `IITD_WIFI`, BSSID
`08:45:d1:62:70:cf`, ch64/5GHz — matches the AP already surveyed in
`a2_wifi_survey.csv` on 2026-08-16, confirming this is the same physical
location). Scope: close gaps in the *existing* Part A work and find
genuinely new stuff, without moving locations. Part B and the report
were explicitly left alone. Everything here is backed by a logged
evidence item (E-11 through E-22 in `data/evidence/evidence_index.csv`)
— cross-reference the E-numbers below against raw command output, not
just this summary.

Read this alongside the existing `data/processed/a2_hop_table.csv`
(now regenerated over 89 internal hops across 84 destinations, up from
23/8) and `data/processed/campus_map_crossref/` (the diff against the
125 internal hops the rest of the class has already documented).

---

## 1. The "1372-byte network limit" isn't a network limit at all (E-11, E-12, E-13)

`a3_pmtu_20260816_193718.txt` binary-searched a hard ceiling at 1372
bytes of ICMP payload (1400 bytes on the wire) against **both** T1
(1 hop away) and T3 (8.8.8.8, ~12 hops away), and concluded this was
"clean path MTU discovery... the network explicitly told us the packet
was too big." That conclusion is wrong, and the real story is more
interesting:

- `netsh interface ipv4 show subinterfaces` shows the **Wi-Fi
  adapter's own IPv4 MTU is statically 1400** — every other adapter on
  this machine (Ethernet, the OpenVPN virtual adapter, loopback) is the
  standard 1500. 1372 + 8 (ICMP) + 20 (IPv4) = 1400 exactly.
- Captured the DHCP handshake live during a release/renew: **no Option
  26 (Interface MTU)** in the OFFER/ACK. IITD's DHCP server isn't
  pushing this.
- Captured on the wire during one "successful" (1372B) and one
  "failing" (1373B) DF ping to 8.8.8.8: exactly **4 packets total**,
  all from the 1372B pings. **Zero packets ever left the NIC** for the
  1373B attempts. Windows' IP stack refused to hand an over-MTU DF
  packet to the driver — the same "Packet needs to be fragmented but DF
  set" string prints for a purely local rejection as for a genuine
  on-wire ICMP Frag-Needed reply, which is what fooled the original
  read.
- **The clamp is IPv4-only.** `Get-NetIPInterface` on the same Wi-Fi
  adapter shows `NlMtu 1500` for IPv6. Proved it isn't just a reporting
  quirk: `ping -6 -l 1452` to Google's IPv6 DNS (1480B on the wire,
  above the IPv4-equivalent 1400B ceiling) succeeds cleanly, same
  radio link, same minute.
- Ruled out a local leftover: no persisted per-adapter MTU override in
  the registry, and no third-party NDIS filter driver (NAC/Cloudpath/
  AnyConnect-style agents are the usual suspect) bound to the Wi-Fi
  adapter — only stock Microsoft components plus Npcap (which
  Wireshark itself just added).
- **Refinement — `ping -f` quietly re-picks the address family (E-23).**
  A non-DF 1400B ping to `iitd.ac.in`/`www.iitd.ac.in` succeeds, which
  looks at first like "the campus tolerates 1400B but 8.8.8.8 doesn't."
  It doesn't — that's two variables changing at once. Windows' `ping -f`
  is IPv4-only (`-6 -f` errors: "`-f` is only supported for IPv4"), so
  the instant you add `-f` to a dual-stack hostname, `ping.exe` silently
  **re-resolves it to the IPv4 address** instead of the IPv6 one it
  would otherwise prefer by default (RFC 6724). Confirmed live:
  `ping -n 3 -l 1400 www.iitd.ac.in` (no `-f`) resolves
  `2001:df4:e000:29::212` and succeeds (IPv6 link MTU 1500); add `-f`
  to the identical command and it resolves `10.10.211.212` instead and
  fails with the same FRAG_NEEDED as `8.8.8.8`. So a DF-flagged 1400B
  ping to campus fails exactly like one to 8.8.8.8 — IPv4-for-IPv4 —
  and the "it worked for iitd.ac.in" case only ever happened because
  dropping `-f` changes the address family *and* removes the DF bit in
  the same step. Root cause is unchanged (IPv4 NlMtu=1400 vs IPv6
  NlMtu=1500 on this adapter); this just documents the flag interaction
  so it doesn't trip up a re-run. Raw output:
  `data/raw/mtu_investigation/iitd_v4v6_1400_confirm_20260821.txt`.

**Net effect:** the 1372B ceiling is real and reproducible, but it's
enforced on *this laptop's* IP stack before a packet ever reaches the
campus network — it is not something T1 or T3 told us, which is
exactly why both showed the identical number despite being 1 hop and
~12 hops away respectively. Full write-up with every command and
output: `data/raw/mtu_investigation/mtu_investigation_writeup_20260820.txt`.
Confirming *why* Windows' WLAN stack lands on exactly 1400 for IPv4 only
would need 802.11 management-frame inspection, which the handout's
rules of engagement rule out (no monitor mode) — flagged as the honest
edge of what could be verified, not asserted as solved.

**Report implication:** A3.2's PMTU write-up should be reframed from
"path MTU to 8.8.8.8 is 1400B" to "this laptop's Wi-Fi IPv4 MTU is
1400B" — same number, different (and more defensible) causal claim.

---

## 2. T5 (mit.edu) measures a CDN edge node, not MIT — and the RTT is physically impossible for the handout's stated distance (E-21)

`a3_ping_sweep_20260816_191817.csv` recorded a 36ms median RTT to T5
(`www.mit.edu`) against the handout's given distance of 12,000 km.

Sanity check: fiber propagates at ~2×10⁵ km/s. 36ms round trip ⇒ 18ms
one-way ⇒ **at most ~3,600 km of fiber**, even assuming a perfectly
straight cable and zero processing delay — under a third of the
claimed distance. **A 36ms RTT to Boston from Delhi is not physically
possible over any real route.**

`nslookup www.mit.edu` explains it immediately:
```
Aliases:  www.mit.edu -> www.mit.edu.edgekey.net -> e9566.dscb.akamaiedge.net
```
It's an Akamai CDN edge node, not MIT's own server. Re-pinged it live:
35-40ms, matching the original sweep almost exactly — the edge node
answering is close by (almost certainly India), not in Massachusetts.

Bonus: the **bare domain** `mit.edu` (no `www.`) resolves to a
*different* Akamai edge cluster (`23.37.51.87`, IPv6 prefix
`2600:140f:201:68e::` vs the www name's `2600:140f:7200:383::`) and a
fresh traceroute to it gets real transit hops and a final RTT of
**177-193ms** — 5x higher, and much more consistent with genuine
international transit. Same domain, one hostname apart, two Akamai
edge nodes roughly 5x apart in latency. Clean demonstration of
hostname-sensitive CDN steering.

**Report implication:** flag this explicitly in A5 — the RTT-vs-distance
plot's T5 point will sit well below the fitted trend line (too fast for
its labeled distance), and that's a real, explainable, reproducible
effect, not measurement noise. The handout's own advice for T3 ("8.8.8.8
is anycast — traceroute it first to see which city/PoP you land in
before estimating distance") turns out to apply just as much to T5,
which the handout didn't flag.

---

## 3. T4 (IIT Bombay) isn't down — its network drops ICMP completely at the border (E-21)

Same ping sweep: T4 (`www.iitb.ac.in`) got **0/50 replies**. Confirmed
this is a deliberate perimeter policy, not an outage:
- `curl -v https://www.iitb.ac.in/` → clean HTTP 200, full page, served
  via Varnish, in about a second.
- RDAP on the resolved IP (`103.21.124.133`) shows it's registered
  directly to **IIT Bombay** (`IITB-IN`) — not a CDN/front, ruling that
  out explicitly.
- `tracert -4 -h 25 www.iitb.ac.in`: normal campus + long-haul hops for
  the first 13 hops (same "long jump" pattern as the 8.8.8.8 path, RTT
  climbing from ~2ms to ~40ms around hop 8), then **total silence for
  all remaining hops** — traceroute never gets a Time-Exceeded from
  anything closer than the destination, and the destination itself
  never answers either.

IITD and IITB apparently run very different ICMP border policies —
worth a direct comparison in the report if you want a cross-campus
observation, since both are IITs on presumably similar NKN/ERNET-style
academic connectivity.

Substituted 20x TCP-connect-time samples (`data/raw/lb_hunt/t4_tcp_connect_rtt.csv`)
as an RTT proxy since ICMP is unusable: 46-75ms for 19/20 samples
(median ~50ms), clearly labeled as a TCP handshake time, not a ping, if
you use it in the A3.1 plot.

---

## 4. A1's public-hop whois, done properly (E-14)

The existing A1 run found **zero** public IPv4 hops within 10 hops of
`www.iitd.ac.in` — correct, but only because that target never leaves
campus addressing at all (it's on-campus end to end). Re-ran against
`mit.edu` (a genuinely external target) instead:

```
hop 6:  10.119.234.162   <- last private/campus hop
hop 7:  136.232.148.177  <- first public hop
```

**The IITD boundary on this path sits exactly between hops 6 and 7.**
RDAP whois on the first 3 public hops:

| hop | IP | org | notes |
|---|---|---|---|
| 7 | 136.232.148.177 | RELIANCEJIO-IN (India) | IITD's transit here is commodity Reliance Jio, not NKN/ERNET |
| 9 | 103.198.140.176 | RJIPL-SG (Reliance Jio, **Singapore**-registered) | RTT ~43-47ms |
| 10 | 103.198.140.81 | RJIPL-SG (same /24) | RTT jumps to **~164-168ms** — a ~120ms single-hop increase within the *same* /24 |

That single-hop ~120ms jump between two addresses in the same /24 is
far too large to be router processing delay — it's consistent with a
real India→Singapore submarine-cable-length hop landing exactly here,
with hop 9 still answered by a domestically-sited router that merely
carries a Singapore-block address before hop 10 becomes the actual
Singapore-sited one. Later hops sit in Akamai's `23.x` range, matching
the T5 CDN finding above — this path likely never reaches an MIT-owned
box either. Full trace + whois: `data/raw/a1_whois_mit_edu_public_hops_20260820.txt`.

---

## 5. Hunting the "load balancer" (E-17, E-18)

Two angles, one clean confirmation and one non-corroboration:

**a) Repeated-trace ECMP test.** Ran `tracert -d -h 20 8.8.8.8` five
times back-to-back. **Every hop was byte-identical across all 5 runs**
— no path flapping from this vantage point to this destination. Makes
sense in hindsight: Windows ICMP echo traceroute hashes per-flow, so a
single destination will always take the same ECMP branch; the class's
own documented ECMP pairs (`10.254.151.9`/`.13` from Cafe Coffee Day,
`10.254.234.1`/`.5` from CSC) were only visible because those teams
traced *many different destinations*, which hash differently — exactly
what the 87-destination mega-batch (finding #6 below) does, and it
paid off (see the new IPv6 ECMP pair below).

**b) TTL/vendor fingerprint sweep** of known hops (direct ping, not
traceroute) — reveals a hardening pattern: `10.184.0.13`, `10.254.236.x`,
`10.254.208.6`, and the class-documented ECMP pairs (`10.254.151.9/13`,
`10.254.234.1/5`) **all answer direct ICMP echo** with TTL=253-255
(Cisco/Juniper-class default). But every hop past the "long jump" on
our own outbound path (`10.255.107.3`, `10.119.233.65`, `10.1.207.69`,
`10.1.200.137`, `10.255.238.122`, `10.152.7.214`) **times out on direct
ping** despite answering traceroute's TTL-exceeded probes fine — classic
control-plane protection (answer transit ICMP, drop ICMP addressed to
the router itself), and it clusters specifically on the higher-value
backbone/edge hops, not the building-level ones.

**c) Could not corroborate** the class CSV's own "Load balancer, Low
confidence" entry (`10.255.237.94`, from Karakoram Hostel). Traced it
twice from here: **100% timeout on all 20 hops**, including hops that
normally respond for every other destination (like `10.184.0.13`).
That's a full ICMP blackhole from this vantage point specifically for
that one IP — either it's topologically unreachable from this subnet,
ICMP-filtered for this specific destination, or the entry doesn't hold
up. Recorded as a genuine non-result, not swept under the rug.

Also worth noting for the report: **`10.184.0.1` (this laptop's
configured default gateway) is a different, separately-answering IP
from `10.184.0.13` (the address that actually answers every hop-1
traceroute probe)** — both TTL=255, both live. Textbook signature of a
VRRP/HSRP-style virtual gateway IP backed by a real router interface
IP, i.e. redundant gateway hardware for this hostel's subnet, not a
single box. Neither IP was in the class's documented list under this
framing — worth adding.

---

## 6. 87-destination traceroute sweep — cross-referenced against the whole class's documented map (E-15, E-16, E-22)

Ignored the handout's 10-15 destination cap per instructions. Combined
`destinations.txt` (13 hosts) with the 95-host subdomain-scan list
(`destinations_subdomain_scan.txt`, pre-filtered from a PentestTools
scan of iitd.ac.in) into `destinations_mega.txt` (87 unique hosts),
ran the full batch, plus 12 extra manually-picked department sites. Hop
table now covers **89 distinct internal hops across 84 destinations**
(previously 23 across 8).

Cross-referenced against `COL334_A1_Campus_Map(Routers).csv` (253 rows
from the whole class, 125 unique already-documented internal hops,
after dropping 19 rows where other teams put an external/end-host IP in
the "Hop IP" column by mistake — excluded those per your instructions,
only intermediate internal hops count). Diffed our hop table against
that list, **then re-filtered again to drop end-host IPs** (a
destination's own address showing up as its own last traceroute hop) —
the naive diff found 43 "new" IPs, but 36 of those were just end hosts
the campus-map filter's private-IP check can't distinguish from real
transit hops. After that correction, **7 genuinely new, previously
undocumented internal intermediate hops**:

| hop | seen via | notes |
|---|---|---|
| `2001:df4:e000:3fd2:361b:2dff:fe9e:6fbf` | 14 destinations, hop 1 | EUI-64-encoded IPv6 (real MAC-derived, not a self-loop — doesn't match this laptop's own MAC) — almost certainly the **IPv6 identity of the same gateway** known in IPv4 as `10.184.0.13`/`10.184.0.1`. No team has documented this address's IPv6 prefix (`2001:df4:e000:3fd2::/64`) at all. |
| `2001:df4:e000:26::24` | 9 destinations, hop 2 | |
| `2001:df4:e000:26::23` | 5 destinations, hop 2 | **Forms an ECMP-style pair with `::24` above** — different destinations consistently land on one or the other at the same position (e.g. `csc`/`dos`/`home`/`maths` → `::23`; `am`/`bi`/`bsa`/`physics`/`mech`/`textile`/`www` → `::24`). IPv4-space equivalent of the class's documented `10.254.234.1/.5` and `10.254.151.9/.13` ECMP pairs — this is the **first IPv6 ECMP pair anyone's documented** in the shared map. |
| `10.254.237.6` | CSE dept hosts (`aih.cse`, `lipikar.cse`, `vayu.cse`) | Fits the same `10.254.X.6` department-distribution-router convention the class already established at `.151.6`, `.208.6`, `.222.6`, `.236.6` — extends the known pattern to another department. |
| `10.254.230.6` | `gisserver.civil.iitd.ac.in` | Same `.X.6` pattern — Civil dept. |
| `10.254.217.6` | `paniit.iitd.ac.in` | Same `.X.6` pattern — PanIIT alumni portal's dept block. |
| `10.184.0.1` | this laptop's own gateway | Documented by other teams only as `10.184.32.13` (a *different* hostel subnet's gateway) — nobody's logged Girnar's own `10.184.0.0/19` gateway pair before. |

Full diff data (both the raw 43 and the corrected 7) is in
`data/processed/campus_map_crossref/`. Note the `.X.6` pattern isn't
universal — a few *end hosts* also happen to end in `.6` (e.g.
`10.10.7.6` serving owncloud.iitd.ac.in) in the class CSV, so it's a
distribution-router convention for the `10.254.x.x` block specifically,
not a campus-wide rule.

---

## 7. Split-horizon DNS, confirmed and quantified

`destinations_subdomain_scan.txt` already flagged this as a caveat
("IITD likely runs split-horizon DNS"); confirmed it directly by
comparing today's on-campus resolutions against that file's externally-
resolved IPs:

| host | external (pentest-tools) | internal (from campus Wi-Fi, today) |
|---|---|---|
| `webmail.iitd.ac.in` | `103.27.8.10` | `10.10.125.176` / `2001:df4:e000:29::125:176` |
| `vpn.iitd.ac.in` | `103.27.9.17` | `10.7.10.73` |
| `vpn2.iitd.ac.in` | `103.27.8.17` | `10.7.10.74` |
| `home.iitd.ac.in` | `103.27.9.24` | `10.10.211.212` / `2001:df4:e000:29::212` (**same IP as `www.iitd.ac.in`** — makes sense, `www` 302-redirects to `home`) |

Every single one differs, cleanly, campus-private-vs-public. Also
noticed `vpn.iitd.ac.in`/`vpn2.iitd.ac.in` sit on adjacent internal IPs
(`10.7.10.73`/`.74`) — likely an active/standby or load-shared VPN
concentrator pair, similar redundancy pattern to the gateway VRRP guess
in section 5.

---

## Housekeeping done alongside the above

- **A4 evidence index was badly behind** (1 logged item out of ~15+
  existing raw files). Backfilled E-2 through E-22 covering every
  pre-existing raw file plus everything generated this session — see
  `data/evidence/evidence_index.csv`.
- **`config.py`'s T2/T3 distance TODOs** (left as `None`) are now
  filled in with cited estimates (IIT Delhi campus area for T2, the
  Mumbai-peering inference for T3) — see the comments in `config.py`
  right above `APPROX_DISTANCE_KM`, and cite the *sources* named there
  in the report, not the placeholder numbers themselves.
- Regenerated `a2_hop_table.csv`, `a2_topology_edges.csv`/`.png`, and
  all three `a3_*.png` plots against the full merged dataset (had to
  upgrade `matplotlib`/`networkx` in this env first — old pins were
  numpy2-incompatible and topology_graph.py/a3_plot_all.py were
  silently broken before this session; both run clean now).
- `destinations_mega.txt` (87 hosts) and `destinations_extra_depts.txt`
  (12 hosts) are new destination lists, kept separate from
  `destinations.txt` so the original starter-list run stays intact as
  its own evidence item.
