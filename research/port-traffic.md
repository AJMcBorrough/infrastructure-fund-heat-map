# IMF PortWatch traffic heat

Matched 90-day windows ending November 21, 2026 and November 21, 2025 (inclusive). The score uses the IMF's daily `portcalls` estimates for the exact named port. It measures all vessel calls in the published series. Vessel calls, TEU, revenue and fund performance are separate metrics.

| Status | Rule |
| --- | --- |
| Hot | Year-over-year calls increased at least 10% |
| Cold | Year-over-year calls decreased at least 10% |
| Steady | Change was between those thresholds |
| Unscored | Either window lacks a daily observation, prior calls are fewer than 30, or an exact series is unavailable |

The thresholds and floor are analyst choices. A reported zero counts as an observed zero. The snapshot records both raw sums and observed days. PortWatch estimates can be revised and small samples can be volatile. Check issuer or port-authority TEU and cargo mix before changing a commercial thesis. Port scores feed the globe alongside the existing editorial labels for other assets. Unscored port observations are excluded from country heat averages. Non-port infrastructure and combined corridor projects lack this port-level measure.

Run `python3 scripts/refresh_port_traffic.py --end 2026-11-21 > /tmp/port-traffic.json`, then compare the result before replacing the published snapshot. Pick an end date with enough reporting lag for a complete window. Add new port mappings only after checking ID, name, country and whether the series covers the tracked terminal or a larger port.

[IMF PortWatch](https://portwatch.imf.org/) · [Daily Ports Data](https://portwatch.imf.org/datasets/IMF::daily-ports-data/about) · [Published snapshot](../data/port-traffic.json)
