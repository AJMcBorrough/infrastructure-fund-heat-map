# Changelog

## 2026-12-05 (filters)
- New filter rows: Region (Fly To), Asset, and Int’l Development Led By (All, US, China, Europe). Lead tags live in data/leads.json, read from each asset's listed backers and owners.
- Removed the "Held by private funds" filter chip; the secondaries angle still shows on each asset card.

## 2026-12-05
- Country dioramas (Claude): every tracked country's report now opens with a rendered miniature (WebP, made offline in Blender) built on Natural Earth borders and coastline, Terrain Tiles elevation and ESA WorldCover 2021 land cover and Sentinel-2 imagery. Project models sit at the recorded coordinates; market and portfolio records stay in the report. "View mapped terrain" switches to the mapped view. Pipeline and per-country checks in `scripts/dioramas/`.
- Country scenes (Claude): deeper relief, a lower camera, bigger project models, a name label on every project, skyline models for real estate and gallery models for art, and framing that keeps every tracked project in view.

## 2026-12-04

- First version in this repository: 89 assets across 9 regions (infrastructure and transport, real estate, art market).
- 17 size figures and 7 owner lists checked against linked sources; the rest are marked to verify.
- Added owners, LPs and secondaries-angle fields, and the "Held by private funds" filter.
