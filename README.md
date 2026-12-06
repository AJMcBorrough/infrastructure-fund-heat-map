# Infrastructure Fund Heat Map

A spinning globe of the world's biggest real assets: transport and infrastructure (Chinese-led and everyone else), real estate, and the art market. Each dot is one project, deal or market, colored hot to cold, with the owners behind it, the main driver, and whether a secondaries angle exists.

Built by AJ McBorrough as a learning project on real assets. All data comes from free public sources, with a link for every checked figure.

## Run it

It is a static site with no build step.

- Prices on the tracker need a free [Twelve Data](https://twelvedata.com/pricing) key, pasted on the page. It stays in the visitor's browser.
- Open it locally: `python3 -m http.server` in this folder, then visit http://localhost:8000 (opening `index.html` straight from disk will not load the data files).
- Publish it: GitHub Pages from the `main` branch, root folder. Pages on a private repository needs a paid GitHub plan; on the free plan, make the repository public first.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The whole page: globe (d3 v7 from cdnjs), filters, why card, table |
| `data/assets.json` | The data. **This is the source of truth.** Edit it directly |
| `data/countries.json` | Country outlines (Natural Earth 1:110m via world-atlas). Do not edit |
| `scripts/make_assets.py` | The one-time seed script that built the first version of `assets.json`. Do not rerun it: it would overwrite later edits |
| `scripts/topo2geo.py` | Converts world-atlas TopoJSON to `countries.json` |
| `estimator.html` | Secondary value estimator: a simplified Takahashi-Alexander cash flow model that prices a fund stake as % of NAV at a target return, next to the latest market average from `data/secondaries.json`. Opened from the "Estimate a secondary price" link on asset cards. Its strategy defaults are illustrative teaching numbers, not sourced |
| `writeups.html` | One-page write-ups on globe assets. Facts are read live from `data/assets.json` and `data/secondaries.json`; only the analysis is stored |
| `data/writeups.json` | The write-ups' analysis: thesis, risks, questions to answer next, and a learning verdict (Dig deeper, Watch or Pass). Never state a figure here that is not in the linked data |
| `tracker.html` | The tracker: listed prices, deals log, fund closes, project stages (stages read `data/assets.json`), secondaries |
| `data/watchlist.json` | Names on the prices tab, with Twelve Data symbols and links to globe assets |
| `data/deals.json` | Deals log: date, buyer, seller, value, status (Announced, Pending, Closed, Stalled), source |
| `data/fund_closes.json` | Fund final closes: manager, size, target, strategy, focus, source |
| `data/secondaries.json` | Secondaries tab: half-yearly volume (LP-led, GP-led), continuation vehicle share and pricing as % of NAV by strategy, all from Jefferies' free reviews. `derived` marks figures worked out from two stated ones |
| `CHANGELOG.md` | Dated log of data changes |
| `AGENTS.md` | Rules for AI tools (Claude, ChatGPT/Codex) working in this repo |

## Data fields (`data/assets.json`)

Top level: `{"as_of": "YYYY-MM-DD", "note": "...", "assets": [ ... ]}`

| Field | Meaning |
| --- | --- |
| `id` | Short unique slug |
| `name` | Display name |
| `cat` | `infra` (transport and infrastructure), `re` (real estate) or `art` (art market) |
| `led` | `china` for Chinese-led, `other` for everyone else |
| `sub` | Type, e.g. Port, Rail, Airport, Energy, Data center, Residential, Auctions and dealers |
| `region` | One of: North America, Latin America, Europe, Middle East, Africa, South Asia, East Asia, Southeast Asia, Oceania |
| `country` | Must match a `name` in `countries.json` to shade the country (e.g. `United States of America`). Small places such as Singapore are not in the outline file; their dots still show |
| `lon`, `lat` | Dot position |
| `usd_bn` | Size in US$ billions, or `null` if not known in dollars |
| `value_text` | Size as the source states it, in words |
| `stage` | Planning, Under construction, Operating, Stalled, and so on |
| `backer` | Short description of who is behind it |
| `heat` | `hot`, `neutral` or `cold`: a judgment from recent news, not a model yet |
| `driver` | One of: Trade route shift, Energy transition, AI and data demand, Interest rates, Policy or subsidy, Geopolitics, Tourism and wealth, Distress or forced sale |
| `note` | One or two plain sentences for a beginner |
| `cfa` | The CFA topic it illustrates. Not shown on the page (removed Dec 6 at AJ's request); kept in the data only |
| `source` | https link for the size figure |
| `verified` | `true` only if the `source` page states the figure |
| `owners` | Owners or sponsors, with stakes where public |
| `owners_source` | https link for the owners |
| `owners_verified` | `true` only if that page names them |
| `lps` | Major limited partners in the owning fund, only where a public disclosure names them; else `""` |
| `sec` | `true` if part of the asset is held through private funds |
| `secondary` | One or two sentences on the secondaries angle |
| `fund` | For `sec` assets: the fund or vehicle that holds the stake, as the source names it; `""` if not identified |
| `manager` | For `sec` assets: the fund manager; `""` if not identified |
| `vintage` | For `sec` assets: the fund's first-close year, or `null` if not known |
| `fund_type` | For `sec` assets: `closed-end`, `open-ended`, `listed` or `unknown` |
| `sec_flag` | For `sec` assets: `likely_gp_led`, `possible_lp_sale`, `recent_secondary` or `none_known` (see below) |
| `sec_flag_reason` | One or two plain sentences on why that flag was chosen |
| `fund_source` | https link for the fund details |
| `fund_verified` | `true` only if that page names the fund or manager |

## Rules

1. Free public sources only. Never invent a number, owner or investor.
2. Set `verified` or `owners_verified` to `true` only after opening a page that states the fact.
3. Mark general patterns as general, not as known facts.
4. Keep `data/assets.json` valid JSON. Check with `python3 -m json.tool data/assets.json > /dev/null`.
5. Log every data change in `CHANGELOG.md`.

## data/leads.json

Maps each asset id to who leads its development or capital: `us`, `china`, `europe` (UK and Switzerland count as Europe). Several values mean a mixed group; an empty list means the lead is from elsewhere. Tags are read from the `backer` and `owners` fields. The page uses it for the "Int’l Development Led By" filter. Picking a lead also draws dashed lines to its projects from a fixed start point (`ORIGIN` in `index.html`): Washington DC for US (navy blue), Beijing for China (dark red), Brussels for Europe (deep purple). The start points are symbols for each side, not the actual source of each deal.

## Secondary angle flags

Asset cards for `sec` assets show a "Secondary angle" box built from the fund fields. Pick the flag with these rules, and explain the choice in `sec_flag_reason`:

| Flag | When to use it |
| --- | --- |
| `likely_gp_led` | The fund is past its planned term and still holds the asset, or the manager has said it plans a continuation vehicle |
| `possible_lp_sale` | A named LP of the fund is publicly cutting private markets exposure, or the fund is late in life with a large NAV left |
| `recent_secondary` | A continuation vehicle or LP stake sale involving this fund has been reported (link it in `fund_source` or the deals log) |
| `none_known` | No signal yet. The default |

Never set a flag other than `none_known` without a source that supports it.
