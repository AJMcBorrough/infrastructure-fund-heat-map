# Changelog

## 2026-12-12 (weekly data update)
- **Owners checked (15):** owners and an owner source added for the biggest records whose owners were unchecked: Medog hydropower (China Yajiang Group, set up by SASAC, [Caixin](https://www.caixinglobal.com/2025-07-28/china-names-duo-helming-construction-of-worlds-largest-hydropower-dam-102346113.html)), Chuo Shinkansen maglev (JR Central, [annual report](https://global.jr-central.co.jp/en/company/ir/annualreport/_pdf/annualreport2025-12.pdf)), HS2 ([GOV.UK](https://www.gov.uk/government/organisations/high-speed-two-limited)), California High-Speed Rail ([Authority](https://www.hsr.ca.gov/about/)), Rail Baltica ([RB Rail](https://www.railbaltica.org/?p=30)), Riyadh Metro ([MEED](https://www.meed.com/rcrc-awards-riyadh-metro-line-2-extension)), Snowy 2.0 ([Department of Finance](https://www.finance.gov.au/government/government-business-enterprises/snowy-hydro-limited)), Suburban Rail Loop ([Big Build](https://bigbuild.vic.gov.au/about/about-the-suburban-rail-loop-authority)), Manila NSCR ([ADB](https://www.adb.org/where-we-work/philippines/south-commuter-railway-project); DOTr receives the trains per [JICA](https://www.jica.go.jp/english/overseas/philippine/information/press/2026/JICA_NSCR_ThirdTrainsetTurnover.html)), Mumbai-Ahmedabad high-speed rail ([NHSRCL](https://www.nhsrcl.in/about-us/about-nhsrcl)), East Coast Rail Link ([Business Today](https://www.businesstoday.com.my/2026/10/06/ecrl-mid-december-2026-launch-possible-says-mrl/)), Brenner Base Tunnel with exact shareholdings ([BBT SE](https://www.bbt-se.com/en/about-us/bbt-se/)), Gordie Howe bridge ([ACS](https://pressroom.grupoacs.com/en/news/gordie-howe-opening)), Lima Metro Line 2 with 2014 award stakes ([Railway Gazette](https://www.railwaygazette.com/lima-metro-line-2-concession-awarded/39351.article)) and Seoul GTX-A ([Etoday](https://www.etoday.co.kr/news/view/1617884)). The ECRL owners field was wrong (it named the builder, CCCC); it now names Malaysia Rail Link, owned by Malaysia's finance ministry.
- **Secondaries:** GTX-A's 2018 equity investors include Kansas Asset Management, a fund manager, so `manager` and `fund_verified` are set; the fund and vintage are not public, and the flag stays `none_known`. For Gordie Howe and Lima Line 2, the named equity holders are builders, not funds, so their secondary text now says a fund holder is not confirmed and explains the general pattern of builders selling P3 stakes to funds after opening.
- **News:** ECRL moved to "Opening": passenger service on the 523 km Gombak to Kota Bharu line starts December 12, 2026 ([Business Today, Dec 3](https://www.businesstoday.com.my/2026/12/03/ecrl-ticket-sales-starts-dec-5-rm88-from-gombak-to-kota-bharu/)). Gordie Howe moved to "Operating": it opened July 27, 2026 ([ENR](https://www.enr.com/articles/63375-44b-gordie-howe-bridge-opens-ending-political-standoff-over-border-crossing)). The maglev note now says JR Central cannot predict an opening date ([annual report](https://global.jr-central.co.jp/en/company/ir/annualreport/_pdf/annualreport2025-12.pdf)). Brightline West's note says it was still seeking a $6bn federal loan in October, aiming to open in 2029 ([FOX5](https://www.fox5vegas.com/2026/10/27/brightline-west-still-waiting-federal-funding-las-vegas-high-speed-rail-project/)). No new assets added; figures unchanged. `as_of` is 2026-12-12.
- **For learning:** Pantheon closed Global Infrastructure Fund V above $10bn this week, the largest infrastructure secondaries fund so far ([IREI, Dec 8](https://irei.com/news/pantheon-surpasses-10b-in-largest-infrastructure-secondaries-fundraise-to-date/)). That much dedicated capital means more buyers for LP stakes and continuation vehicles in infrastructure funds. Also note the P3 pattern on Gordie Howe: builders take equity to win the contract, then often sell it to infrastructure funds once the asset is open and earning steady availability payments.

## 2026-12-06 (site check after the source checks)
- `as_of` in `data/assets.json` moved to 2026-12-06, the date of the latest source checks. No figures changed.
- Asset cards, the table and the write-ups now label the figure "Key figure" instead of "Size": after the source checks, 33 assets show a stated fact such as route length, capacity or vacancy where no source gives a cost. Long key figures are set smaller on cards so they no longer fill the card.
- The globe's summary line says when all key figures are checked, and the "Figures" filter row hides itself when there is nothing unchecked to hide. It comes back if a new unchecked asset is added.
- The country picker lists the countries with tracked assets first, then all other countries.

## 2026-12-06 (why card coverage)
- Added sourced why cards for all 89 asset details and filled the 30 missing country briefs. Existing one-page write-ups remain available.

## 2026-12-06 (remaining source checks)
- Sourced a precisely scoped observation for each of the 40 remaining unverified records. The tracker now has 89 checked display observations. Prior unverified estimates are retained in the audit, alongside scope and source details. The Piraeus ownership disclosure also records the two named shareholdings as of June 2026.

## 2026-12-06 (portfolio polish)
- New `about.html`: what the globe, tracker, estimator and write-ups show, how to read the dots and lines, the free sources used, how figures are checked, limits, and a clear "not investment advice" note. Every page's nav links to it.
- Unverified assets are now marked everywhere: on the globe their dots are rings instead of solid (same small size), with a legend entry; asset cards show a "Not yet verified" tag; the tracker's project stages say "size not yet verified"; and a new "Figures: All / Checked only" filter hides them from the globe and table.
- Phone fixes: the page nav wraps, the country picker no longer runs under the zoom buttons, long names in the hot and cold lists wrap beside their dot, and the asset table drops the region and type rows on small screens (the country is already under each name).
- README rewritten for visitors, with screenshots in `docs/screenshots/`. No data files changed.

## 2026-12-06 (country scenes: more and larger infrastructure)
- Country miniatures re-rendered with tracked projects twice as large (15% of the frame), with more detailed models: gantry cranes, container yards and ships at ports, twin runways, terminals and airliners at airports, trains on viaducts.
- Added context infrastructure from Natural Earth: major highways and railways with trains and lorries, main ports and airports, and the largest cities as skylines. Terrain, elevation, greenery and framing are unchanged.

## 2026-12-06 (one-page write-ups)
- New page `writeups.html` and file `data/writeups.json`: draft one-page notes for the four assets whose fund details are sourced (Stargate Abilene, Safe Harbor Marinas, JFK New Terminal One, Sizewell C). Facts and sources are pulled live from `data/assets.json` and the market price from `data/secondaries.json`; the JSON holds only the thesis, risks, questions and a learning verdict, for AJ to edit.
- Asset cards with a write-up link to it from the Secondary angle box, and every page's nav links to the write-ups.

## 2026-12-06 (secondary value estimator)
- New page `estimator.html`: enter a fund's strategy, vintage, NAV, unfunded commitment, term, growth, target return and NAV markdown, and it projects yearly calls, distributions and NAV with a simplified Takahashi-Alexander model, prices the stake as % of NAV, shows the IRR and multiple at a test price, and a sensitivity table. The latest market average comes from `data/secondaries.json`. Strategy defaults (growth, bow, yield, term) are round teaching numbers, not sourced, and the page says so.
- Asset cards with a Secondary angle box link to it ("Estimate a secondary price"), and the globe and tracker nav bars link to it. No data files changed.

## 2026-12-06 (tracker: secondaries tab)
- New "Secondaries" tab on `tracker.html`: tiles for the latest half-year, a stacked chart of LP-led and GP-led volume from H1 2024 to H1 2026, a chart of LP portfolio pricing as a percent of NAV by strategy (real estate and infrastructure highlighted), and the secondaries fund closes from `data/fund_closes.json`.
- New data file `data/secondaries.json`. Every figure is from Jefferies' free Global Secondary Market Reviews ([Jan 2025](https://jefferies.com/wp-content/uploads/sites/4/2025/02/Jefferies-Global-Secondary-Market-Review-January-2025.pdf), [Jul 2025](https://www.jefferies.com/wp-content/uploads/sites/4/2025/08/Jefferies-Global-Secondary-Market-Review-July-2025.pdf), [FY2025 summary](https://www.jefferies.com/insights/the-big-picture/2025-global-secondary-market-review-another-record-breaking-year/), [Jul 2026](https://www.jefferies.com/wp-content/uploads/sites/4/2026/07/Jefferies-Global-Secondary-Market-Review-July-2026.pdf)). LP-led volume for H1 and H2 2024 and all of H2 2025 are worked out from stated totals and are marked `derived`. Infrastructure pricing appears only for mid 2026, the first period Jefferies broke it out.

## 2026-12-06 (secondary angle on asset cards)
- Assets held through private funds (`sec: true`, 8 assets) now show a "Secondary angle" box on their card: fund, manager, vintage, fund type, a flag and the reason for it. New fields in `data/assets.json`: `fund`, `manager`, `vintage`, `fund_type`, `sec_flag`, `sec_flag_reason`, `fund_source`, `fund_verified` (defined in `README.md`).
- Fund details checked for 4 assets: Sizewell C (INPP and the Nuclear Liabilities Fund, [IPE Real Assets](https://realassets.ipe.com/news/la-caisse-and-amber-infrastructure-to-help-fund-uks-sizewell-c-nuclear-plant/10131769.article)), Stargate Abilene (Blue Owl Real Assets funds, [Crusoe](https://www.crusoe.ai/resources/newsroom/crusoe-blue-owl-capital-and-primary-digital-infrastructure-enter-joint-venture)), Safe Harbor Marinas (Blackstone Infrastructure funds, [Blackstone](https://www.blackstone.com/news/press/blackstone-infrastructure-completes-acquisition-of-safe-harbor/)), JFK New Terminal One (Carlyle, [Carlyle](https://www.carlyle.com/ja/global-insights/jfk-new-terminal-one)). None of these sources names a specific fund or vintage, so those stay blank. The other 4 are left to verify.
- All 8 flags are `none_known`: no source shows a planned continuation vehicle or LP sale yet. Sizewell C's secondaries note now says most of Amber's share sits in a listed fund.

## 2026-12-06 (country shading)
- Countries now carry a light heat tint: the average heat of the projects in view in each country (warm for hot, blue for cold), using IMF PortWatch scores for ports where they exist. Hot and cold countries are tinted at about 20 to 32% opacity, neutral ones at 12%, and countries with no tracked project stay clear, so the dots and funding lines stay in front.

## 2026-12-06 (IMF port coverage refresh)
- Refreshed the six comparable port records and documented the source, windows and four coverage exceptions. Darwin moved from hot to steady.

## 2026-12-06 (port traffic and research notes)
- Brought ChatGPT's PR 16 and PR 17 into main. They had been merged into other PR branches, not main. Port heat for six of ten ports now comes from IMF PortWatch vessel calls over matched 90-day windows, and asset cards show the counts (`data/port-traffic.json`, `scripts/refresh_port_traffic.py`). The research book and evidence records are now in `research/`. The CFA row stays removed, as decided in PR 20.
## 2026-12-06 (tracker: free-plan swaps)
- Twelve Data's free plan covers only US exchange listings (no OTC, no foreign exchanges), so foreign-only names are swapped: ICTSI to EPHE (ICTSI about 24% of it), CK Hutchison to EWH (about 5.6%), Aena to PAC (US-listed Mexican airport peer), ASUR to its NYSE listing ASR. China Merchants Port, COSCO Shipping Ports, Adani Ports and Vonovia have no good US stand-in, so they stay on the list with a link to a free quote page.

## 2026-12-06 (tracker: no CFA tie-in)
- Removed the CFA tie-in from the tracker's price detail card and from `data/watchlist.json`, and the "CFA link" row from the globe's asset cards, at AJ's request. The `cfa` field stays in `data/assets.json` but is no longer shown.

## 2026-12-05 (figure verification)
- Checked 19 additional tracked figures against source documents. The audit accompanies 40 remaining records with leads and scope checks for the next pass. No ownership verification flags changed.
## 2026-12-05 (tracker page)
- New page `tracker.html` with four tabs: Listed prices, Deals log, Fund closes, Project stages. The globe and the tracker link to each other, and `index.html#asset=<id>` now opens the globe on that asset.
- New data files: `data/watchlist.json` (33 listed stocks and ETFs, each linked to globe assets where relevant), `data/deals.json` (11 deals, each with a source link), `data/fund_closes.json` (11 fund closes, each with a source link).
- Prices load in the visitor's browser from Twelve Data with their own free key (kept only in that browser). No prices are stored in the repo and none are made up.

## 2026-12-05 (bigger project models)
- Country miniatures re-rendered with larger project models (7.5% of the frame width, up from 5.5%) and an amber ring around each, so the tracked infrastructure stands out. Crowded models step down in size rather than drop out.

## 2026-12-05 (bolder funding lines)
- Funding lines are darker and thicker: US navy blue, Europe deep purple, China dark red, each with a thin white edge so they stand out over ocean and land.

## 2026-12-05 (funding lines)
- Picking US, China or Europe under Int’l Development Led By now draws dashed funding lines to each project it backs: from Washington DC in blue, Beijing in dark red and Brussels in purple. Projects with more than one lead get a line from each side when that side is picked.

## 2026-12-05 (filters)
- New filter rows: Region (Fly To), Asset, and Int’l Development Led By (All, US, China, Europe). Lead tags live in data/leads.json, read from each asset's listed backers and owners.
- Removed the "Held by private funds" filter chip; the secondaries angle still shows on each asset card.

## 2026-12-05 (weekly data update)
- Verified 15 assets against linked pages: CK Hutchison ports sale ([Baird Maritime/Reuters](https://www.bairdmaritime.com/shipping/ports/ck-hutchison-ports-sale-to-push-through-without-two-panama-terminals-reports-say)), Hudson Tunnel $16.1bn ([ENR](https://www.enr.com/articles/59491-more-pieces-of-16b-hudson-river-rail-tunnel-come-together)), Stargate Abilene $11.6bn ([RCR Wireless](https://www.rcrwireless.com/20250522/ai-ml/crusoe-openai-stargate)), Safe Harbor Marinas $5.65bn ([Blackstone](https://www.blackstone.com/news/press/blackstone-infrastructure-completes-acquisition-of-safe-harbor/)), TAZARA $1.4bn ([The Citizen](https://www.thecitizen.co.tz/tanzania/news/national/tazara-secures-1-4-billion-for-chinese-company-to-operate-railway-for-30-years-4973134)), Lobito $753m ([Trafigura](https://www.trafigura.com/news-and-insights/press-releases/2025/lobito-atlantic-railway-secures-usd753-million-to-accelerate-development-in-angola/)), Riyadh Metro $22.5bn ([Arab News](https://www.arabnews.com/node/2581311)), Mozambique LNG $20bn ([ENR](https://www.enr.com/articles/62538-20b-mozambique-lng-project-restarts-construction-after-four-year-security-halt)), Dangote refinery $20bn ([Nairametrics](https://nairametrics.com/2023/12/10/dangotes-20-billion-refinery-to-aid-nigerias-economic-transformation-femi-otedola/)), Laos-China Railway $5.9bn ([AidData](https://china.aiddata.org/projects/85304)), Grand Paris Express over EUR 36bn ([Journal du Geek](https://www.journaldugeek.com/2026/09/27/mauvaise-nouvelle-pour-le-grand-paris-express/)), Manila North-South Commuter Railway PHP 873.6bn ([Gulf News](https://gulfnews.com/world/asia/philippines/philippines-races-toward-2027-launch-of-north-south-commuter-railway-nscr-1.500693858)), Bogota Metro Line 1 $5.75bn ([SCMP](https://www.scmp.com/news/china/article/3369839/bogota-mayor-presses-chinese-led-consortium-more-metro-workers-auditors-flag-delays)); owners for Jakarta-Bandung rail ([Antara](https://en.antaranews.com/news/431864/finance-ministry-to-acquire-60-percent-stake-in-whoosh-train-operator)) and Port of Darwin ([AFP](https://www.spacewar.com/afp/260521065842.fhpnzov4.html)).
- Corrected: Manila NSCR size from "about $19bn" to about $15.4bn; Bogota Metro from "about $4bn" to $5.75bn; CK ports figure now $23bn for 43 terminals.
- News: Panama seized CK Hutchison's two canal terminals after a January court ruling, and buyers pushed to close without them; Mozambique LNG restarted (40% complete, first LNG 2029); Grand Paris Express lines 16 and 17 slipped to 2028; Indonesia's Finance Ministry is taking the 60% Whoosh stake and its debt over 80 years; Bogota auditors flagged delays.
- No new assets added. Total stays at 89.
- For learning: Safe Harbor sits in Blackstone's infrastructure platform, which is generally open-ended, so investors exit through redemptions or secondary sales rather than a continuation vehicle. Whoosh shows the other side of real-asset risk: when a project cannot cover its debt, the outcome depends on who absorbs it, here the Indonesian state over 80 years.

## 2026-12-05
- Country dioramas (Claude): every tracked country's report now opens with a rendered miniature (WebP, made offline in Blender) built on Natural Earth borders and coastline, Terrain Tiles elevation and ESA WorldCover 2021 land cover and Sentinel-2 imagery. Project models sit at the recorded coordinates; market and portfolio records stay in the report. "View mapped terrain" switches to the mapped view. Pipeline and per-country checks in `scripts/dioramas/`.
- Country scenes (Claude): deeper relief, a lower camera, bigger project models, a name label on every project, skyline models for real estate and gallery models for art, and framing that keeps every tracked project in view.

## 2026-12-04

- First version in this repository: 89 assets across 9 regions (infrastructure and transport, real estate, art market).
- 17 size figures and 7 owner lists checked against linked sources; the rest are marked to verify.
- Added owners, LPs and secondaries-angle fields, and the "Held by private funds" filter.

## 2026-12-06 (field verification follow-up)
- Audited cost, capacity, ownership, funding and stage for the 40 assets from the remaining-source-check batch. Attached separate evidence and exceptions by field, and corrected verified ownership or operating details where public sources supported them.
