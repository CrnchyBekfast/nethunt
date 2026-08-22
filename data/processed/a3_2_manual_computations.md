# A3.2 — size-sweep linear fit (mechanical least-squares only)

Source: `data/processed/a3_size_sweep_20260816_192422.csv`. Fit is min RTT (ms) vs payload size (bytes). No 'what the slope/intercept is made of' interpretation included — that's the write-up.

**FLAG:** T3 (8.8.8.8) at 1400B timed out completely (no reply in 30/30 pings) — excluded from the fit below, which therefore uses only 4 of the 5 required points for T3. T1 (10.184.0.1) at 1400B succeeded but the raw log for that run shows repeated `TTL expired during reassembly` replies from 10.184.0.13 mixed in with the successful ones (both counted toward T1's 30/30 received, since Windows ping still logged them as timing replies) — this is a genuinely open thread, not yet explained, and should be investigated before the report is finalized.

| Target | Points used | Slope (ms/byte) | Slope (µs/byte) | Intercept (ms) |
|---|---|---|---|---|
| T1 (10.184.0.1) | 5/5 (64,256,512,1024,1400) | 0.000919 | 0.919 | 0.801 |
| T3 (8.8.8.8) | 4/5 (64,256,512,1024 — 1400B timed out) | 0.000000 | 0.000 | 55.000 |

Raw min-RTT-per-size values used:

| Size (B) | T1 min RTT (ms) | T3 min RTT (ms) |
|---|---|---|
| 64 | 1.0 | 55.0 |
| 256 | 1.0 | 55.0 |
| 512 | 1.0 | 55.0 |
| 1024 | 2.0 | 55.0 |
| 1400 | 2.0 | TIMED OUT (0/30 replies) |