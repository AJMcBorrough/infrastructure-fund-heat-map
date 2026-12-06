# IMF PortWatch traffic heat

Matched 90-day windows ending November 27, 2026 and November 27, 2025 (inclusive). The score uses the IMF's daily `portcalls` estimates for the exact named port. It measures all vessel calls in the published series. Vessel calls, TEU, revenue and fund performance are separate metrics.

| Status | Rule |
| --- | --- |
| Hot | Year-over-year calls increased at least 10% |
| Cold | Year-over-year calls decreased at least 10% |
| Steady | Change was between those thresholds |
| Unscored | Either window lacks a daily observation, prior calls are fewer than 30, or an exact series is unavailable |

The thresholds and floor are analyst choices. A reported zero counts as an observed zero. The snapshot records both raw sums and observed days. PortWatch estimates can be revised and small samples can be volatile. Check issuer or port-authority TEU and cargo mix before changing a commercial thesis. Port scores feed the globe alongside the existing editorial labels for other assets. Unscored port observations are excluded from country heat averages. Non-port infrastructure and combined corridor projects lack this port-level measure.

Run `python3 scripts/refresh_port_traffic.py --end 2026-11-27 > /tmp/port-traffic.json`, then compare the result before replacing the published snapshot. Pick an end date with enough reporting lag for a complete window. Add new port mappings only after checking ID, name, country and whether the series covers the tracked terminal or a larger port.

[IMF PortWatch](https://portwatch.imf.org/) · [Daily Ports Data](https://portwatch.imf.org/datasets/IMF::daily-ports-data/about) · [Published snapshot](../data/port-traffic.json)

## Coverage check on December 6, 2026

Queried the [IMF Daily Ports Data feature service](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0/query) for the same port IDs, both full 90-day windows, and the port catalog for Kuwait and Singapore. The November 28 feed contained only 89 observed days for the matched series, so the published windows end November 27. No missing day was treated as a zero.

| Asset | Exact series | Calls, current / prior | Result |
| --- | --- | ---: | --- |
| piraeus | port908 | 1157 / 1253 | steady (-7.66%) |
| darwin | port280 | 207 / 189 | steady (9.52%) |
| gwadar | port431 | 7 / 0 | Unscored: zero prior calls, below the 30-call floor. |
| hambantota | port678 | 207 / 136 | hot (52.21%) |
| vizhinjam | port2150 | 135 / 85 | hot (58.82%) |
| chancay | port2272 | 104 / 100 | steady (4%) |
| lekki | port2403 | 66 / 80 | cold (-17.5%) |
| tuas | None identified | — | No verified terminal-level series. Singapore aggregate is wider than this asset. |
| mubarak | None identified | — | No verified asset-level series. |
| ck-ports | None identified | — | Multi-port transaction without one asset-level traffic series. |

The Kuwait lookup returned Shuaiba, Mina Al Zour, Shuwaikh and Mina Al Ahmadi. The Singapore lookup returned a regional Singapore record, Serangoon Harbor and an offshore oil terminal. None is the named terminal under review. CK Hutchison is a multi-port transaction with no single matching series. Keep these four rows visible as unscored. The November 27 snapshot moves Darwin from hot to steady under the existing threshold.
