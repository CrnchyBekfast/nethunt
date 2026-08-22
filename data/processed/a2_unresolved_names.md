# A2.1 — hostnames that did not resolve

Handout: "If a name doesn't resolve, that's still a result. Note it and move on."
Compiled by grepping every raw traceroute file for `Unable to resolve target
system name` (Windows `tracert`'s literal failure string). Facts only — no
interpretation of *why* each one failed.

| Hostname | Source file | Note |
|---|---|---|
| `uber.com` | `data/raw/a2_traceroutes_20260821_012153.txt` | resolved successfully in an earlier run (appears with hops in `a2_hop_table.csv`) — inconsistent resolution across runs, not a permanently dead name |
| `store.steampowered.com` | `data/raw/a2_traceroutes_20260821_012153.txt` | same — resolved earlier, failed here |
| `cw.iitd.ac.in` | `data/raw/a2_traceroutes_20260821_012153.txt` | never seen resolving in any run |
| `info.iitd.ac.in` | `data/raw/a2_traceroutes_20260821_012153.txt` | never seen resolving in any run |
| `proxy.iitd.ac.in` | `data/raw/a2_traceroutes_20260821_012153.txt` | never seen resolving in any run |
| `smtp4.iitd.ac.in` | `data/raw/a2_traceroutes_20260821_012153.txt` | never seen resolving in any run |
| `hostels.iitd.ac.in` | `data/raw/extra_traces/extra_dept_traces.txt` | never seen resolving in any run |
| `gymkhana.iitd.ac.in` | `data/raw/extra_traces/extra_dept_traces.txt` | never seen resolving in any run |

8 unresolved-name events across 8 distinct hostnames (2 of which — `uber.com`,
`store.steampowered.com` — resolved fine in a separate run, so the failure
looks transient/DNS-flaky rather than the name being genuinely dead; the
other 6 never resolved in any run attempted).
