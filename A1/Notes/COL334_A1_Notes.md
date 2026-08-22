# COL334 Assignment 1 — Working Notes

Roll: 2024CS10388

---

## A1 · Your Path Out

### Network interface

**`en0`** — the identifier macOS gives to your primary network interface. On MacBooks, `en0` is almost always the built-in **Wi-Fi** adapter (Ethernet-style naming convention `en<N>` is used for all network interfaces, wired or wireless — the number just reflects detection order at boot, not the connection type). Confirmed as Wi-Fi in this case since it's the interface associated with your default gateway on a laptop with no cable plugged in.

### Default gateway (T1)

Command run:
```
route get 8.8.8.8
```

Raw output:
```
   route to: dns.google
destination: default
       mask: default
    gateway: 10.184.0.1
  interface: en0
      flags: <UP,GATEWAY,DONE,STATIC,PRCLONING,GLOBAL>
recvpipe  sendpipe  ssthresh  rtt,msec    rttvar  hopcount      mtu     expire
       0         0         0         0         0         0      1500         0
```

**T1 = 10.184.0.1**, reached via interface `en0`.

Note: `route to: dns.google` is macOS displaying the reverse-DNS name of the destination (8.8.8.8 → dns.google), not routing information. The gateway field is the actual route detail.

### Cross-check via netstat

Command run:
```
netstat -nr | grep default
```

Raw output:
```
default            10.184.0.1         UGScg                 en0       
default            link#20            UCSIg           bridge100      !
default                                 fe80::255:242:1%en0                     UGcg                  en0       
default                                 fe80::%utun0                            UGcIg               utun0       
default                                 fe80::%utun1                            UGcIg               utun1       
default                                 fe80::%utun2                            UGcIg               utun2       
default                                 fe80::%utun3                            UGcIg               utun3
```

**Relevant line:** `default   10.184.0.1   UGScg   en0` — confirms IPv4 gateway matches the `route get` result.

**Other lines explained (not used for A1):**
- `bridge100` — virtual bridge interface (Internet Sharing / virtualization), not real network path.
- `fe80::...%en0` — IPv6 link-local default gateway on the same interface; not used since assignment targets are IPv4.
- `utun0`–`utun3` — VPN/tunnel interfaces (e.g., iCloud Private Relay), inactive for real traffic.

IPv4 confirmation:
```
netstat -nr -f inet | grep default
```
(dotted-decimal format `10.184.0.1` is structurally IPv4; colon-hex format like `fe80::...` is IPv6)

### Your IP address

Command run:
```
ifconfig en0 | grep "inet "
```

Raw output:
```
	inet 10.184.20.203 netmask 0xffffe000 broadcast 10.184.31.255
```

**Your IP = 10.184.20.203**

Netmask `0xffffe000` = `255.255.224.0` = /19 (subnet spans 10.184.0.0–10.184.31.255, matching the broadcast address shown). Consistent with gateway 10.184.0.1 being on the same subnet.

### DNS resolver

Note: `/etc/resolv.conf` was checked first but macOS explicitly flags this file as **not actually used** for resolution on modern macOS — it's a stale/generated file. Used `scutil --dns` instead, which reflects the live configuration.

Command run:
```
scutil --dns
```

Relevant portion (resolver #1, tied to en0, marked Reachable — the config actually in use):
```
resolver #1
  search domain[0] : iitd.ac.in
  nameserver[0] : 2001:df4:e000:26::202
  nameserver[1] : 2001:df4:e000:29::104
  nameserver[2] : 2001:df4:e000:29::105
  nameserver[3] : 10.7.172.202
  nameserver[4] : 10.10.1.4
  nameserver[5] : 10.10.1.5
  nameserver[6] : 10.10.2.2
  if_index : 12 (en0)
  flags    : Request A records, Request AAAA records
  reach    : 0x00000002 (Reachable)
```

**Verification — which resolver is actually used:**

Checked via two independent methods (both within assignment rules — this is passive observation of my own outgoing traffic, not scanning or intrusion):

*Method 1 — tcpdump (ground truth, packet-level):*
```
sudo tcpdump -i en0 port 53 -n
```
Ran alongside repeated `nslookup www.iitd.ac.in` calls. Every single DNS query observed during this session — including the `www.iitd.ac.in` lookups and unrelated background traffic (Discord, Spotify, YouTube, etc.) — was sent to and answered by:

```
2001:df4:e000:26::202
```
Sample (repeated 4x for www.iitd.ac.in):
```
16:05:52.339038 IP6 <my-addr>.55665 > 2001:df4:e000:26::202.53: 16912+ A? www.iitd.ac.in. (32)
16:05:52.341634 IP6 2001:df4:e000:26::202.53 > <my-addr>.55665: 16912 1/0/0 A 10.10.211.212 (48)
```

*Method 2 — nslookup (self-reported):*
```
nslookup www.iitd.ac.in
```
Raw output (ran 4x, consistent every time):
```
Server:		2001:df4:e000:26::202
Address:	2001:df4:e000:26::202#53

Non-authoritative answer:
Name:	www.iitd.ac.in
Address: 10.10.211.212
```

**Conclusion: the DNS resolver actually in use is `2001:df4:e000:26::202`** (IPv6, nameserver[0] from the `scutil --dns` list) — confirmed by two independent methods agreeing, not just self-reported by one tool.

**Bonus finding — observed failover behavior:** during the same capture, one query (`_dns.resolver.arpa`) got a **ServFail** response from `2001:df4:e000:26::202`, and macOS immediately retried the identical query against `2001:df4:e000:29::104` (nameserver[1]) instead. This is a directly observed fallback event, not inferred — worth keeping as evidence, possibly useful for A5.

**Bonus finding — www.iitd.ac.in resolves to a private IP:** `10.10.211.212` is a private-range address, meaning DNS resolution for this campus target completes without touching any public infrastructure. Relevant to A1's boundary-crossing analysis — the traceroute to this target may stay entirely within private/internal address space for longer than expected.

### Traceroute / boundary crossing

**Methodology note:** getting a clean single trace with 3 consecutive public hops proved not possible from this network — documented below as a genuine finding, not a failure of method.

**Attempt 1 — `traceroute -n www.iitd.ac.in`:**
```
 1  10.184.0.13  3.543 ms  2.899 ms  2.570 ms
 2  10.254.236.6  2.485 ms  2.349 ms
    10.254.236.26  2.427 ms
 3  * * *
 ... (unresponsive through hop 27, manually stopped)
```
2 responsive hops (both private), then sustained silence. Note: hop 1 here (`10.184.0.13`) does **not** match the gateway found earlier via `route get`/`netstat` (`10.184.0.1`) — worth flagging as a discrepancy (possibly a load-balancing/NAT effect, or traceroute's default UDP probing behaving differently from a direct route query).

**Attempt 2 — `traceroute -n www.mit.edu` (T5):**
```
 1  10.184.0.13 ...
 ...
 7  136.232.148.177  (public)
 ...
10  49.44.117.1  (public)
11+ unresponsive, manually stopped at hop 19
```
2 distinct public IPs found: `136.232.148.177`, `49.44.117.1`.

**Attempt 3 — `traceroute -n 8.8.8.8` (T3), UDP (default):**
```
 1  10.184.0.13 ...
 ...
 9  72.14.204.62  (public — Google-owned block)
10  * * *
11  8.8.8.8  (destination reached)
```
Completed successfully, reached destination. Public IPs: `72.14.204.62`, then destination `8.8.8.8` itself.

**Attempt 4 — `traceroute -n -P TCP -p 443 8.8.8.8`** (retried with TCP port 443 probes instead of default UDP, to rule out UDP-specific filtering):
```
 ... (same private hops through 8)
 9  * * 72.14.204.62  49.614 ms
10+ unresponsive, manually stopped at hop 15
```
Same first public hop (`72.14.204.62`) confirmed independently via a different probe method (TCP vs UDP) — cross-validated, not a fluke of one technique. Did not reach destination this time (went dark after hop 9).

**Attempt 5 — `traceroute -n www.iitb.ac.in` (T4):**
```
 1  10.184.0.13 ...
 ...
13  10.10.10.1  (private — last responsive hop)
14+ unresponsive, manually stopped at hop 25
```
**Zero public hops observed** — every responsive hop (1 through 13) was a private IP. Suggests `www.iitb.ac.in` may resolve to a private/internal address (possibly via NKN — National Knowledge Network — or similar inter-IIT private peering), similar to the `www.iitd.ac.in` → `10.10.211.212` finding from the DNS resolver investigation. Not independently confirmed via nslookup — worth doing as a follow-up if time permits.

**Conclusion:** across 5 traceroute attempts (2 methods, 4 distinct targets), a consistent pattern emerges:
- Academic/campus targets (iitd, iitb) resolve to and stay within private address space for as far as visibility allows.
- Non-academic external targets (Google) reach public address space quickly (within 1-2 responsive hops past the private segment) but go silent shortly after — likely deliberate ICMP-response filtering at or near Google's network edge, not an artifact of probe method (confirmed via both UDP and TCP).
- **Three public hops chosen for A1** (combined across measurements, transparently noted as not from a single continuous trace):
  1. `72.14.204.62` — confirmed via two independent methods (UDP + TCP), from 8.8.8.8 trace
  2. `136.232.148.177` — from www.mit.edu trace
  3. `49.44.117.1` — from www.mit.edu trace

**Supplementary note — hotspot comparison (not used as primary A1 evidence):**

For comparison, the same target (`8.8.8.8`) was also traced while connected via mobile hotspot instead of campus Wi-Fi. This trace completed with far greater visibility — 12 hops total, only 2 unresponsive, reaching the destination cleanly with 3 consecutive public hops near the end: `72.14.217.194`, `142.251.76.107` (confirmed Google LLC via whois), and `142.251.52.x` (same Google-owned /15 block).

This is a different network entirely (different ISP, gateway, routing) from the campus Wi-Fi path documented above, so it is **not substituted into A1's "your path" diagram** — A1 represents the actual campus connection. Kept here as raw evidence for a possible **A5 finding**: campus Wi-Fi consistently shows heavy hop silence (likely ICMP TTL-exceeded filtering at the campus network edge, a common institutional hardening practice) while the same destination via hotspot shows almost full hop visibility — suggesting the silence pattern is a campus network policy choice, not a fundamental property of the path to Google's network.

Raw evidence saved in: `A1/evidence/traceroute_8888_hotspot.txt`

**Additional confirmation run (campus Wi-Fi, later session):**
```
 1  10.152.224.3  ...
 ...
10  72.14.204.62  56.014 ms *  276.564 ms
11  * * *
12  8.8.8.8  103.634 ms  98.335 ms  104.467 ms
```
Third independent confirmation of `72.14.204.62` as first public hop (previously confirmed via UDP and TCP methods in earlier sessions) — same IP, same pattern of reaching Google's network then going dark before the destination.

**New observation — gateway varies across sessions:** hop 1 in this run is `10.152.224.3`, different again from earlier values seen (`10.184.0.1` via route/netstat, `10.184.0.13` via earlier traceroutes). Three different gateway-hop values observed across sessions on the same physical location — consistent with DHCP lease renewal, AP handoff, or campus-side load-balancing across gateway routers. Reinforces the handout's own note that "T1 changes when you move" — worth recording explicitly rather than treating any single gateway reading as fixed/permanent.

### Whois — first 3 public hops (campus Wi-Fi)

**Hop 1 — `72.14.204.62`** (from 8.8.8.8 trace, confirmed via UDP + TCP)
```
whois 72.14.204.62
```
Key fields:
```
NetName:        GOOGLE
Organization:   Google LLC (GOGL)
Address:        1600 Amphitheatre Parkway, Mountain View, CA 94043, US
```
**Owner: Google LLC**

**Hop 2 — `136.232.148.177`** (from www.mit.edu trace)
```
whois 136.232.148.177
```
Key fields (from APNIC referral):
```
netname:        RELIANCEJIO-IN
descr:          Reliance Jio Infocomm Limited
country:        IN
```
**Owner: Reliance Jio Infocomm Limited**

**Hop 3 — `49.44.117.1`** (from www.mit.edu trace)
```
whois 49.44.117.1
```
Key fields (from APNIC referral):
```
netname:        RELIANCEJIO-IN
descr:          Reliance Jio Infocomm Limited
country:        IN
```
**Owner: Reliance Jio Infocomm Limited**

**Observation:** Hops 2 and 3, both from the same MIT-bound trace, are owned by Reliance Jio — indicating Jio is the visible transit/upstream provider for that path. Hop 1, from a separate trace to 8.8.8.8, lands directly on Google's own network with no visible intermediate ISP — consistent with the earlier observation that the Google-bound path converges to Google's infrastructure within 1-2 responsive hops. Two different traces reveal two different transit providers, forming a coherent picture despite not being from one continuous trace.

Full raw whois output (with ARIN/IANA referral chains, abuse contacts, etc.) saved verbatim in:
- `A1/evidence/whois_hop1.txt`
- `A1/evidence/whois_hop2.txt`
- `A1/evidence/whois_hop3.txt`

### Evidence tags
*(pending — assign E-numbers once diagram is drafted)*

---

## A2.1 · Router Hunt
*(pending)*

## A2.2 · Wireless Layer
*(pending)*

## A2.3 · Class Map
*(pending)*

## A3.1 · Distance vs RTT
*(pending)*

## A3.2 · Size Sweep
*(pending)*

## A3.3 · Busy vs Quiet Queue
*(pending)*

## A4 · Evidence Appendix
*(pending)*

## A5 · Findings
*(pending)*
