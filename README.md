# COL334 A1 Toolkit — Mapping the Machine You Live On

Team: **2024AM10227** & **2024CS10388**
Deadline: **21-08-2026, 23:59 IST** (today is 15-08-2026 — six days)

Scripts to automate the measurement/parsing grind so you spend your time on
the parts that are actually graded: the reasoning in A2's hop-role guesses,
the tightness of B2's filters, and the honesty of A5/B3's write-ups. Nothing
here decides those for you on purpose.

Every command in this toolkit stays inside the handout's rules of
engagement: no auth attempts, no SNMP, no exploits/vuln scanners, no
`-T4`/`-T5` timing, no scanning of student/staff devices, no monitor-mode
capture. It's traceroute, ping, tshark reads, and whois — nothing else.

---

## 0. Setup

```bash
cd col334-a1-toolkit
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
```

You also need, on PATH:
- **Wireshark / tshark / dumpcap / capinfos** — required by the handout anyway for Part B. Install it now and confirm it works, per the handout's own warning ("it wouldn't install" isn't an extension).
- **whois** — usually preinstalled on Linux/macOS. On Windows, skip `a1_local_snapshot.py`'s whois step and use an online whois lookup instead, pasting the result in as evidence by hand.

Run every script from the repo root (or anywhere — they all resolve paths off `config.py`, not your cwd).

---

## 1. Directory structure

```
col334-a1-toolkit/
├── README.md                 (this file)
├── config.py                 team identity, targets, paths, filename helpers
├── requirements.txt
├── destinations_sample.txt   starter list for A2.1 — copy to destinations.txt and extend
├── scripts/
│   ├── a1_local_snapshot.py      A1 — interface/route/gateway + confirm traceroute + whois
│   ├── a2_traceroute_batch.py    A2.1 — batch traceroute over your destination list
│   ├── a2_hop_aggregate.py       A2.1 — builds the hop table (traces/positions/RTT/role)
│   ├── a2_topology_graph.py      A2.1 — builds + renders the topology graph
│   ├── a2_wifi_survey.py         A2.2 — parses your OS's Wi-Fi scan into a running CSV
│   ├── a3_ping_sweep.py          A3.1 — 50 pings each to T1-T5, min/median/max
│   ├── a3_size_sweep.py          A3.2 — size sweep on T1/T3 + linear fit
│   ├── a3_continuous_ping.py     A3.3 — 5-min continuous ping, busy/quiet
│   ├── a3_plot_all.py            A3 — generates all three required plots
│   ├── b1_pcap_rtt_extract.py    B1 — RTT median/p95 per window from your pcaps (PL1/PL2)
│   ├── b1_byte_breakdown.py      B1 Q2 — biggest non-workload byte consumer
│   ├── b2_anomaly_scan.py        B2 — surfaces anomaly *candidates*, you tighten the filters
│   ├── evidence_log.py           A4 — running E-1...E-n index, no gaps, ever
│   └── submission_check.py       final pre-flight check against the handout's checklist
└── data/
    ├── raw/          evidence-grade raw command output (cite directly in A4)
    ├── processed/    parsed CSVs + generated plots
    ├── captures/     put your 12 .pcapng files here for local B1/B2 analysis
    ├── logs/         put your 12 netlab_gen_*.log files here
    └── evidence/     evidence_index.csv lives here
```

---

## 2. Naming conventions (exact — the automated checker is unforgiving)

Team tag, sorted alphabetically, capitals, no spaces/hyphens:

```
2024AM10227_2024CS10388
```

(`2024AM10227` sorts before `2024CS10388` — `AM` < `CS` — so this order is fixed regardless of who uploads.)

| Deliverable | Exact filename |
|---|---|
| Part A PDF | `A1_2024AM10227_2024CS10388_partA.pdf` |
| Part B ZIP | `A1_2024AM10227_2024CS10388_partB.zip` |
| Capture (per window) | `<ROLL>_D<d>_W<w>.pcapng` — e.g. `2024AM10227_D1_W2.pcapng` |
| Log (auto-named by netlab_gen.py — don't rename) | `netlab_gen_<ROLL>_D<d>_W<w>.log` |

Part B ZIP internal layout — nothing else, no `__MACOSX`, no `.DS_Store`, no nested extra folder:

```
A1_2024AM10227_2024CS10388_partB.zip
├── report.pdf
├── captures/    12 .pcapng — 6 per teammate
├── logs/        12 .log
└── analysis/    scripts (this toolkit can live here)
```

On macOS, zip from the terminal, not right-click → Compress:
```bash
zip -r A1_2024AM10227_2024CS10388_partB.zip A1_2024AM10227_2024CS10388_partB/ -x "*.DS_Store"
```

All of this is baked into `config.py` — import from it rather than retyping roll numbers anywhere.

---

## 3. TODOs baked into config.py — fill these in before relying on the plots

- **`CAPTURE_DAYS`** — the handout leaves D1/D2 as blank `DD-MM` fields for your section. Lock in two actual dates with your teammate and fill them in.
- **`APPROX_DISTANCE_KM`** — T4 (~1100 km) and T5 (~12,000 km) are given directly in the handout. T1 is ~0 by construction. T2 and T3 are marked `None` — look them up yourself and cite the source, exactly as A3.1 asks. (`8.8.8.8` is anycast — traceroute it first to see which city/PoP you actually land in before you estimate a distance.)

---

## 4. Workflow, in the order the handout presents it

### A1 — Your Path Out
```bash
python scripts/a1_local_snapshot.py \
    --who "Ritwik Sehrawat, 2024AM10227" \
    --where "wherever you actually are"
```
Gives you interface config, routing table, your guessed T1, a confirming traceroute (T1 should be hop 1), and whois for the first three public hops — all as one evidence-ready text block. Log it:
```bash
python scripts/evidence_log.py add --type "command output" \
    --who "Ritwik Sehrawat, 2024AM10227" --where "..." \
    --supports "A1 gateway/whois" --file data/raw/a1_local_snapshot_....txt
```
Separately: photograph your actual AP/wall port, **with a handwritten placard in frame** (roll numbers, date, location — a typed caption doesn't count), and log that as a `photo` evidence item. Draw the diagram itself by hand/Figma/whatever — this toolkit doesn't do that part, it just gets you the facts to put on it. Both teammates run this independently, then merge into one side-by-side diagram showing where your paths converge/diverge.

### A2.1 — The router hunt
```bash
cp destinations_sample.txt destinations.txt   # edit: 10-15 destinations total
python scripts/a2_traceroute_batch.py --dests destinations.txt
python scripts/a2_hop_aggregate.py
python scripts/a2_topology_graph.py
```
Split the destination list with your teammate so you're not duplicating traces from the same vantage point, then run `a2_hop_aggregate.py` over both your CSVs together for a richer merged table. `data/processed/a2_hop_table.csv` has the Hop IP / traces / positions / RTT / suggested-role columns the handout wants — the role column is a heuristic, not your answer; write your own reasoning in the report. `a2_topology_graph.py` renders a first-pass graph — expect to relabel it by hand for clarity.

### A2.2 — The wireless layer
```bash
python scripts/a2_wifi_survey.py --location "Library, 2nd floor"
```
Run once per location, 3+ locations, ideally split between you two. Appends to `data/processed/a2_wifi_survey.csv`. If a location's evidence is a photo, remember the placard.

### A2.3 — The class map
Manual step — copy rows from `a2_hop_table.csv` / `a2_wifi_survey.csv` into `COL334_A1_Campus_Map.xlsx`, plus verify two other teams' rows. No script for this; it's a shared spreadsheet and a judgment call.

### A3 — The Delay Experiment
```bash
python scripts/a3_ping_sweep.py --t1 <your gateway IP>       # A3.1
python scripts/a3_size_sweep.py --t1 <your gateway IP>       # A3.2
python scripts/a3_continuous_ping.py --label busy            # A3.3, run at a busy hour
python scripts/a3_continuous_ping.py --label quiet           # A3.3, run at a quiet hour
python scripts/a3_plot_all.py                                 # all three plots at once
```
Plots land in `data/processed/a3_1_rtt_vs_distance.png`, `a3_2_rtt_vs_size.png`, `a3_3_rtt_vs_time.png`. `a3_size_sweep.py` prints slope/intercept per target directly — quote those numbers.

### A4 — Evidence
Not a separate data-collection task — every script above already writes its raw output to `data/raw/`. As you generate each one, log it:
```bash
python scripts/evidence_log.py add --type "command output" \
    --who "..." --where "..." --supports "..." --file data/raw/....txt
python scripts/evidence_log.py list
```
This guarantees E-numbers with no gaps (it only ever appends) — pick your best 10-15 out of everything logged and paste them into the appendix, citing each E-number inline wherever you make the claim it backs.

### A5 — Three Findings
Manual — write these from what A2/A3 actually showed you. No script writes your findings for you; that's the point of the exercise.

### B — The Stakeout
1. Both teammates install Wireshark, confirm `dumpcap -D` lists an interface, agree your 6 capture windows (within 15 min of each other) across two days spanning all three bands.
2. Per window: start capture → run `netlab_gen.py --roll <ROLL> --day <d> --window <w>` (write down the printed `SEED_TAG`) → let the capture run its full 10 minutes.
3. Copy your `.pcapng` files into `data/captures/` and `.log` files into `data/logs/` for local analysis (they still get submitted from wherever you're assembling the final ZIP — this toolkit's `data/` folder is just your working copy).

```bash
python scripts/b1_pcap_rtt_extract.py --roll 2024AM10227 --t1 <gateway>   # PL1/PL2 source data
python scripts/b1_byte_breakdown.py data/captures/2024AM10227_D1_W1.pcapng  # repeat per window for Q2
python scripts/b2_anomaly_scan.py data/captures/2024AM10227_D1_W1.pcapng    # repeat per window for the hunt
```
Run `b1_pcap_rtt_extract.py` separately per teammate (each on their own 6 captures), then combine both CSVs into PL1/PL2. `b2_anomaly_scan.py` gives you starting filters and candidate frames — you still open Wireshark, confirm each one, and tighten the filter until it isolates exactly the anomaly. Fill in your `ROLL / SEED_TAG / TOKEN / INTERVAL` block by hand from what you actually find, not from what the script guesses.

### B3 — Argue Against Yourself
Manual, 400-600 words. No script for this either.

### Viva prep
The only genuinely in-person, both-of-you-together requirement. Re-read your own hop table and B2 filters beforehand — you'll be asked to point at your own evidence live.

---

## 5. Before you upload

```bash
python scripts/submission_check.py --parta path/to/A1_2024AM10227_2024CS10388_partA.pdf
python scripts/submission_check.py --partb-dir path/to/unzipped_partB_folder
```
Checks filenames, roll-number formatting, exactly 12+12 files, no stray `.DS_Store`/`__MACOSX`, and flags (heuristically — verify by eye) any pcapng that looks like it was re-saved by Wireshark rather than written directly by dumpcap/tshark. A re-saved capture scores that window zero, so don't skip this.

Handout's own six-point checklist, restated:
- [ ] Both filenames use both roll numbers, alphabetical, capitals
- [ ] Part A is one PDF, 20 pages or fewer
- [ ] The ZIP has exactly 12 `.pcapng` and 12 `.log` files
- [ ] Every capture filename matches `<ROLL>_D<d>_W<w>.pcapng` exactly
- [ ] No pcapng has been opened and re-saved, converted, or merged
- [ ] Both names and roll numbers are on page 1 of both reports

---

## 6. Piazza clarifications baked into this toolkit (as of 16-08-2026)

Official rulings from the course forum that change the workflow described
above — check Piazza yourself for anything more recent than this date.

- **A4 evidence tags apply to A2 as well as A1**, not A1 alone. One
  evidence item can support several diagram/table elements — you don't
  need a separate E-number per router.
- **Placards are for AP/router photos only.** Command-output evidence does
  NOT need a placard. Instead, every raw-output script in this toolkit now
  prepends an `identity_stamp()` (whoami + hostname) to prove the session
  is genuinely yours — that's the accepted substitute, per the prof.
- **`traceroute -T -p 443` (a "tcptraceroute" style probe) is permitted**
  as a supplement when default UDP traceroute returns all `* * *` — but
  you must still run and document the default command too.
  `a2_traceroute_batch.py --tcp-fallback` does both automatically.
- **A2's "two machines elsewhere on campus"** means finding ≥2 more hops
  in your topology hunt via extra destinations — not literally running
  traceroute from 3 separate physical devices. `destinations_sample.txt`
  reflects this.
- **A1 should be done on the IITD network**, not a personal hotspot — the
  task explicitly asks where your packet crosses the IITD boundary.
- **Part B is strongly recommended on campus**, not from home — technically
  allowed, but the prof notes it's harder to defend your findings if not.
- Fewer than 3 public hops in A1's whois section is fine — report what you
  actually get.
- Two teammates can trace to different A1 destinations — no requirement to
  match.

---

## 7. What this toolkit deliberately does NOT do

- Decide A2.1's hop roles, A2.3's verification calls, A3's delay-component explanations, A5's findings, or B3's essay — those are the graded reasoning.
- Write your B2 display filters for you — it hands you a candidate frame set and a starting filter; narrowing it to an exact match is the skill being graded.
- Touch anything off the fixed-targets/campus-infrastructure list, attempt authentication, run SNMP, or use aggressive scan timing — matches the handout's rules of engagement exactly.
- Draw your A1/A2 diagrams — those need to be actual diagrams (hand-drawn, Figma, draw.io, whatever), not CSVs.
