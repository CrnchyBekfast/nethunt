# A2.2 — Wi-Fi survey: mechanical counts

Computed directly from `data/processed/a2_wifi_survey.csv`. No interpretation below — just counts and groupings; the 'why'/'what it means' write-up is left for the report.


**Total survey rows:** 57  
**Total distinct BSSIDs (virtual + physical, all locations):** 57


## Per-location breakdown

| Location | Rows | Distinct BSSIDs | Distinct SSIDs (named) | Grouped physical AP radios* |
|---|---|---|---|---|
| GCL, Bharti Building | 13 | 13 | 5 | 4 |
| IV 4A10 | 27 | 27 | 7 | 7 |
| WB-05, Girnar | 17 | 17 | 3 | 3 |

*Physical AP radios = distinct BSSIDs clustered by identical MAC prefix (all octets but the last), since one physical radio commonly broadcasts one virtual BSSID per SSID x band. Total across all 3 locations: **14 physical AP groupings observed** (note: same physical AP may have been re-surveyed if locations were near each other — this counts groupings per visit, not unique campus-wide radios).


## Physical AP grouping detail (MAC-prefix clusters)


### GCL, Bharti Building

| MAC prefix (radio) | BSSIDs in group | SSIDs seen | Bands/channels seen |
|---|---|---|---|
| `70:df:2f:04:a9:xx` | 1 | eduroam | 2.4GHz/ch6 |
| `84:9c:a4:da:46:xx` | 1 | JioAirfiberA6 | 5GHz/ch124 |
| `a0:23:9f:fc:69:xx` | 5 | IITD_IOT, IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch6, 5GHz/ch60 |
| `a0:23:9f:fc:c2:xx` | 6 | IITD_IOT, IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch11, 5GHz/ch100 |

### IV 4A10

| MAC prefix (radio) | BSSIDs in group | SSIDs seen | Bands/channels seen |
|---|---|---|---|
| `7a:44:9a:90:56:xx` | 1 | A | 2.4GHz/ch6 |
| `7c:ad:4f:13:5c:xx` | 8 | IITD_IOT, IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch11, 5GHz/ch149 |
| `88:9c:ad:5b:52:xx` | 8 | IITD_IOT, IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch6, 5GHz/ch40 |
| `88:9c:ad:5b:8e:xx` | 6 | IITD_IOT, IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch1, 5GHz/ch100 |
| `ae:f2:3c:f9:d5:xx` | 1 | DIRECT-ctDCP-L2640DW_BRd5e6 | 2.4GHz/ch1 |
| `ec:01:d5:d9:66:xx` | 2 | IITD_Secure_GUEST, IITD_WIFI | 2.4GHz/ch11 |
| `f2:a6:54:af:cd:xx` | 1 | DIRECT-SpDCP-B7535DW_BRcdc1 | 2.4GHz/ch1 |

### WB-05, Girnar

| MAC prefix (radio) | BSSIDs in group | SSIDs seen | Bands/channels seen |
|---|---|---|---|
| `08:45:d1:62:70:xx` | 7 | (hidden/blank), IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch11, 5GHz/ch64 |
| `84:f1:47:27:4c:xx` | 7 | (hidden/blank), IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch1, 5GHz/ch44 |
| `a4:9b:cd:ea:eb:xx` | 3 | IITD_Secure_GUEST, IITD_WIFI, eduroam | 2.4GHz/ch6 |

## SSID scope — which SSIDs appear at how many of the 3 locations

| SSID | # locations seen at | Which locations |
|---|---|---|
| `IITD_Secure_GUEST` | 3 / 3 | GCL, Bharti Building, IV 4A10, WB-05, Girnar |
| `eduroam` | 3 / 3 | GCL, Bharti Building, IV 4A10, WB-05, Girnar |
| `IITD_WIFI` | 3 / 3 | GCL, Bharti Building, IV 4A10, WB-05, Girnar |
| `IITD_IOT` | 2 / 3 | GCL, Bharti Building, IV 4A10 |
| `(hidden/blank SSID)` | 1 / 3 | WB-05, Girnar |
| `JioAirfiberA6` | 1 / 3 | GCL, Bharti Building |
| `A` | 1 / 3 | IV 4A10 |
| `DIRECT-SpDCP-B7535DW_BRcdc1` | 1 / 3 | IV 4A10 |
| `DIRECT-ctDCP-L2640DW_BRd5e6` | 1 / 3 | IV 4A10 |

## Channel distribution (2.4GHz)

| Channel | BSSID count |
|---|---|
| 1 | 8 |
| 6 | 10 |
| 11 | 12 |

**BSSIDs seen on channels 3, 4, or 8 (the overlapping/non-standard set): 0**

All 2.4GHz BSSIDs observed fall on channels ['1', '6', '11'] — i.e. entirely within the non-overlapping {1, 6, 11} set.


## Channel distribution (5GHz)

| Channel | BSSID count |
|---|---|
| 40 | 4 |
| 44 | 3 |
| 60 | 4 |
| 64 | 3 |
| 100 | 8 |
| 124 | 1 |
| 149 | 4 |

## Non-IITD / non-AP devices seen (facts only, not analysis)

| SSID | Location | BSSID | Note |
|---|---|---|---|
| `JioAirfiberA6` | GCL, Bharti Building | 84:9c:a4:da:46:f0 | personal/mobile hotspot |
| `A` | IV 4A10 | 7a:44:9a:90:56:fd | generic/unlabelled SSID, likely personal hotspot |
| `DIRECT-SpDCP-B7535DW_BRcdc1` | IV 4A10 | f2:a6:54:af:cd:c1 | printer Wi-Fi Direct |
| `DIRECT-ctDCP-L2640DW_BRd5e6` | IV 4A10 | ae:f2:3c:f9:d5:e6 | printer Wi-Fi Direct |