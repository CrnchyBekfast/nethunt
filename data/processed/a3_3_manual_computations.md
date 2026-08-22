# A3.3 — busy vs quiet continuous-ping summary stats (mechanical only)

Source: `data/processed/a3_continuous_busy_20260816_193906.csv` (busy window,
16-08-2026 ~19:39 IST) and `a3_continuous_quiet_20260817_010615.csv` (quiet
window, 17-08-2026 ~01:06 IST), both T3 = 8.8.8.8, 5 minutes continuous.
No "which delay component moved / is the queue steadily full or spiky"
interpretation included — that's the write-up.

| Window | n | min | p25 | median | mean | p95 | max | std dev |
|---|---|---|---|---|---|---|---|---|
| Busy (16-08, ~19:39) | 300 | 55.0 | 56.0 | 57.0 | 61.00 | 78.0 | 197.0 | 14.20 |
| Quiet (17-08, ~01:06) | 299 | 55.0 | 55.0 | 56.0 | 57.11 | 62.1 | 107.0 | 5.67 |

## Elevated-sample counts (two threshold definitions, both purely mechanical)

| Window | Samples > 1.2x median | % | Samples > median + 2 std dev | % |
|---|---|---|---|---|
| Busy | 24 / 300 | 8.0% | 11 / 300 | 3.7% |
| Quiet | 10 / 299 | 3.3% | 10 / 299 | 3.3% |

(299 vs 300 samples: one ping in the quiet run has no logged reply — a single
dropped/timed-out probe, not a data-processing error.)
