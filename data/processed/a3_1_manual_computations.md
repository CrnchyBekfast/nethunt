# A3.1 — propagation delay estimate vs measured (mechanical computation only)

Formula given in handout: propagation delay = distance / (2x10^8 m/s), one-way. Doubled below for round-trip comparison against measured RTT. No 'why' explanation included — that's the write-up.

| Target | Distance (km) | One-way prop. delay (ms) | Round-trip prop. delay est. (ms) | Measured min RTT (ms) | Measured median RTT (ms) | min - RTT-estimate (ms) | median - min gap (ms) |
|---|---|---|---|---|---|---|---|
| T1 | 0 | 0.0000 | 0.0000 | 1.0 | 2.0 | 1.000 | 1.0 |
| T2 | 0.8 | 0.0040 | 0.0080 | 1.0 | 2.0 | 0.992 | 1.0 |
| T3 | 1150 | 5.7500 | 11.5000 | 55.0 | 57.0 | 43.500 | 2.0 |
| T4 | 1100 | 5.5000 | 11.0000 | N/A (0/50 replies) | N/A | N/A | N/A |
| T5 | 12000 | 60.0000 | 120.0000 | 34.0 | 36.0 | -86.000 | 2.0 |