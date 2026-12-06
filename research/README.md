# Global real-assets research database

This journal covers listed infrastructure vehicles, operators, REITs, real-asset trusts, collectible-market businesses, and selected private projects that explain where capital and control sit. The map has 45 tracked jurisdictions at the baseline. Use the global coverage universe for future batches even when the map has no corresponding dot.

## How to use the database

Start with [records.json](records.json) for entity IDs, relationships, ownership and observations. Join country cards and traffic records on existing `data/assets.json` IDs. Preserve source links and observation dates in every downstream inference. A case-study entry is a starting point for underwriting. Its maturity differs from an independently verified map figure. For recurring numeric updates, append an observation with period, publication date, as-of date, metric, unit, currency, scope, figure source, page or section, and any discrepancy with prior values. Add the exchange and ticker, ISIN or CIK when available. Record listings or share-class conversions as events under the same issuer ID.

## How to read control and influence

For each asset, record the local concession grantor and license holder before tracing the immediate legal parent, beneficial ownership, voting rights, lender security, EPC contractor, and operator. Each role can belong to a different country. For instance, a contractor can gain backlog without the sponsor gaining equity control. Track equity committed, actually funded, amount drawn, operating capacity, and concession rights as separate measures. Compare their year-over-year and three-year share by host region and sector. To assess movement in influence, look for several completed transactions or operating transfers and measure concentration. Mark proposed deals and disputed stakes separately.

- **China.** Compare state contractor awards with actual equity acquisitions and port rights. The BRI tracker shows both dimensions and has its own reporting perimeter. For competing corridors compare tariffs, border delays, service frequency, and binding cargo contracts. Chancay and TAZARA provide different forms of exposure. 
- **Europe.** Cross-border rail frequently layers EU funding, national financing and local execution. An airport operator such as Aena illustrates European corporate ownership overseas, which is economically different from a public connectivity grant. Track concession lengths, regulated returns, and construction exposure.
- **Türkiye and the Gulf.** Trace privately controlled Turkish operating companies separately from sovereign-backed Gulf developers, lenders, and port operators. Bea Mountain is a case for tracing entity control. ACWA and Ndayane illustrate different mechanisms for Gulf capital and influence.
- **United States.** Compare official financing such as DFC lending with US-listed fund ownership, sponsors, and engineering contracts. Lobito makes it possible to trace distinct US, South African, and African multilateral financing roles. In Canada, Asia-bound LNG logistics make trade exposure distinct from ownership.
- **Regional and smaller actors.** Track DBSA and AFC, host-country sponsors, Singapore logistics capital and Indian infrastructure trusts as principals in their own right. Compare their shares of financing, retained ownership, and operational authority through time. Smaller actors become more relevant when repeat commitments convert to deployed capital.

## Capital flows and listed valuation

Use trading currency and local reporting currency with dated FX. Compute market capitalization on diluted or outstanding shares according to the use case, and enterprise value with debt and applicable minority interests. Base the first pass on price/NAV and cost of capital for funds, P/FFO and implied cap rates for REITs, EV/EBITDA and leverage for operators, and distribution coverage for trusts. Document adjustments and forecast periods. Pair holdings percentages with share class, filing date and beneficial-owner methodology. Index manager holdings can be primarily client assets.

For funds, value net share creations using the appropriate NAV or issuer-reported flow. Separate market movement, FX, subscriptions, redemptions, dividend reinvestment and changes in assets under management. For corporates, separate operating cash flow, capex, debt draws and paydowns, disposals, dividends and repurchases. At the project level match sponsor commitments against financial close and disbursement. An investment moving between vehicles inside one manager can leave group-level exposure broadly intact while changing the reported exposure of individual vehicles.

## Cross-asset hypotheses

| Test | Mechanism | Evidence that would support it | What could break the thesis |
| --- | --- | --- | --- |
| Port expansion to warehouse demand | Reliable and lower-cost linehaul increases shipper adoption and shifts location preferences | Calls and TEU both improve, road dwell falls, absorption and signed leases rise near the gateway | Transshipment has little local storage demand, customs adds delays, new land supply swamps demand |
| Airport access to hospitality | New seats and lower travel costs expand origin markets and weekday or seasonal demand | New routes persist, passenger mix changes, hotel occupancy and real room rates improve relative to matched markets | Visitors substitute between airports, additional rooms absorb demand, seats run below schedule |
| Rail access to housing | Shorter commutes enlarge the effective labor market and support station-area demand | Measured accessibility improves and signed rents or sales outperform comparable areas after controls | Rates reduce affordability, zoning blocks development, fares erode time savings |
| Improved access to cultural collectibles | More repeat visitors and higher local incomes can deepen the buyer pool and support galleries and auctions | Attendance, unique buyers, sell-through and comparable repeat-sales returns improve net of fees | Auction mix improves while comparable prices stagnate, speculative supply rises, fees erase gains |
| Rival corridors to fund exposures | Shippers route freight to the corridor offering the best combination of price and reliability | Multi-quarter tonnes, tariffs and freight contracts shift, with a measurable effect on issuer margins | Both routes serve distinct origins or both benefit from growing mineral output |
| Mine buildout to nearby real assets | Payroll, industrial procurement and improvements in power and road access support specific tenants | Binding expansions, funded grid/road works and signed leases precede sustained occupancy growth | Company camps absorb housing demand, extraction is cyclical, environmental and tenure disputes delay growth |

Date each thesis with a baseline and check against matched peers wherever observable. Split announced, budgeted, awarded, financed, built and operating stages. Retain the scenario when evidence weakens and record the invalidating observation. Rank prospective project locations by observable procurement and funding milestones before using sponsors’ announcements in forecasts.

## Secondaries diligence

Use separate records for a confirmed secondary transaction, a disclosed review or sale process, and an inferred liquidity signal. For private LP interests capture vintage, reference NAV date, price expressed as a percentage of NAV, unfunded commitments, fees, consent and transfer constraints. For GP-led deals capture rollover options, conflicts, valuation date, leverage and asset concentration. For direct stakes capture concession approval, pre-emption, assumed obligations and rights being sold. For fractional collectibles capture venue restrictions, actual trade prices, volume, fees and settlement. Public shares trade routinely, and a discount to NAV can flag a research opportunity. Put it in the valuation record unless an identifiable transfer or corporate process warrants a secondaries entry.

## Coverage and maintenance

These are starter cases, with Africa, the Americas, Europe, the Middle East, South and East Asia, Southeast Asia and Oceania represented. Track coverage by exchange, industry, region and vehicle type. Build a repeatable screen for mid-sized and major listed vehicles using liquidity and local market capitalization as recorded inputs. Flag locally material projects even when no public proxy exists. Refresh traffic on comparable windows, issuer data after reporting events, and ownership after regulatory filings or deals. Use the [audit queue](asset-audit.json) for figures still under review and log rejected matches so a later pass can avoid repeating them.

## Entity and market notes

### iShares Global Infrastructure ETF

Global · fund

Transurban and Aena were each approximately 5% of a November 2026 issuer holdings snapshot.

**Exposure.** Aena, Transurban.

**Next check.** Compare daily shares outstanding and holdings on matching dates. AUM changes combine market returns and flows.

[Source](https://www.blackrock.com/us/individual/products/239746/ishares-global-infrastructure-etf-igf)

### Prologis

Global · listed reit

Q3 2026 core FFO per share was $1.60. Full-year guidance midpoint of $6.27 implies about 20.5× at a $128.37 December 4 close.

**Exposure.** Industrial and port catchments.

**Next check.** Underwrite effective rents, lease expiries, land supply, strategic-capital fee revenue and cap-rate sensitivity.

[Source](https://ir.prologis.com/news-events/press-releases/detail/1055/prologis-reports-third-quarter-2026-results)

### SPDR Gold Trust

Global · physical trust

FY2026 net creations of 16.4m shares corresponded to about 1.51m ounces of gold.

**Exposure.** Gold exposure distinct from mine operating margins.

**Next check.** Use creations and redemptions alongside ounces held. Attribute the change in USD value separately to spot and fees.

[Source](https://files.spdrgoldshares.com/spdr-cms/2026-12/SPDR_Gold_Trust_Form_10K_Q4-2026.pdf#page=33)

### Aena

Europe / Latin America · listed operator

Nine-month 2026 EBITDA was approximately €3.08bn. Aena reported the closing of the acquisition of 100% of the Galeão concessionaire’s equity.

**Exposure.** IGF, Brazil airport real estate.

**Next check.** Monitor traffic, regulated charges, concession capex and refinancing. Keep issuer equity and acquired SPV equity distinct.

[Source](https://www.aena.es/en/press/aena-earns-a-profit-of-1774.7-million-euros-in-the-first-nine-months-of---2026.html)

### Mapletree Logistics Trust

Asia-Pacific · listed reit

September 2026 portfolio of 172 properties valued at approximately S$13.1bn. Wuxi transfer to a sponsor-related RMB fund was disclosed.

**Exposure.** Logistics, related-party asset transfer.

**Next check.** Track closing, proceeds, impact on distributable income and buyer governance.

[Source](https://investor.mapletreelogisticstrust.com/misc/MLT_PPT_2QFY2627_final.pdf#page=23)

### Brookfield Infrastructure Partners

Global · listed partnership

Research lead on capital recycling across Brazil transmission and Indian gas assets. Verify allocations against the infrastructure issuer disclosures before using in a model.

**Exposure.** Infrastructure exits and refinancing.

**Next check.** Capture committed acquisition capital, proceeds received, retained stakes, leverage and FFO changes separately.

[Source](https://bn.brookfield.com/sites/brookfield-bn-v2/files/Brookfield-BN-IR-V2/2026/Q3/2026-q3-bn-interim-report.pdf#page=44)

### ACWA Power

Middle East / Global · listed operator

Sponsor reported 112 assets across 16 countries and a Noor Energy 1 project refinancing of SAR9.7bn.

**Exposure.** Solar and desalination, project finance.

**Next check.** Track tariff and offtaker terms, limited-recourse debt, dividend restrictions and currency of receipts.

[Source](https://www.acwapower.com/en/media-center/latest-news/acwa-reports-stable-nine-month-net-income-as-q3-performance-gains-momentum/)

### IndiGrid

South Asia · listed infrastructure trust

Issuer disclosure provides a starting point for transmission and storage exposures in India.

**Exposure.** Domestic infrastructure yield.

**Next check.** Track acquisitions, debt maturities and distributions, with sensitivity to contracted availability and refinancing.

[Source](https://nsearchives.nseindia.com/corporate/INDIGRID_05112026181434_PR.pdf#page=2)

### Transurban

Oceania / North America · listed operator

FY26 North America traffic and revenue grew at different rates, approximately 3.5% and 14%.

**Exposure.** IGF, commuter catchments.

**Next check.** Decompose toll resets, vehicle mix and existing corridor volumes before projecting growth.

[Source](https://www.transurban.com/news/understanding-our-fy26-results)

### Hagerty

North America · listed operator

Collector-vehicle insurance, membership and marketplace are distinct revenue streams.

**Exposure.** Collectibles ecosystem.

**Next check.** Track policies, retention, loss ratios and auction fees. Vintage-vehicle price changes may affect exposures through several channels.

[Source](https://www.sec.gov/Archives/edgar/data/1840776/000184077626000019/a26-q1xinvestorxdeck05x0.htm)

### Franco-Nevada

Global · listed royalty company

Royalty and streaming exposure introduces asset-specific contract and operating counterparty risk. Cobre Panama is a diligence lead.

**Exposure.** Mines and infrastructure access.

**Next check.** Watch formal approvals, permitted operations and actual deliveries under the stream.

[Source](https://www.franco-nevada.com/investors/overview/default.aspx)

### Bea Mountain Mining Corporation

Liberia · private operator

Audited FY2023 profit was US$136.236m. The filings distinguish the immediate Avesoro entity from the Canadian parent.

**Exposure.** Liberian-registered operating company, Günal ownership lead.

**Next check.** Reconcile beneficial ownership disclosures with current voting/control records. Track fiscal terms, power, transport and mine reinvestment.

[Source](https://leiti.org.lr/sites/default/files/documents/BMMC%20Liberia%20stat%202023_v2-sign%20%285%29.pdf#page=4)

### Port of Ndayane

Senegal · project

DP World-led deepwater development adds a potential Atlantic transshipment and logistics node.

**Exposure.** UAE investment, Senegal, British development finance.

**Next check.** Watch dredging, first berth delivery, customs performance, hinterland works and anchor carriers.

[Source](https://www.dpworld.com/en/ports-terminals/senegal)

### Lobito Atlantic Railway

Angola / DRC · project

AFC reports US$753m at close. DBSA separately reports US$786m. The existing railway concession and potential Zambia extension have separate financing scopes.

**Exposure.** DFC, DBSA, AFC, TAZARA rival corridor.

**Next check.** Reconcile close dates and financing perimeter. Watch shipper contracts, tonnes, through tariffs and border dwell times.

[Source](https://www.africafc.org/news-and-insights/news/afc-achieves-financial-close-on-landmark-us-753-mm-lobito-corridor-railway-project-marking-a-major-milestone-for-regional-integration-and-economic-transformation)

### StepStone infrastructure secondaries

Global · private fund

Disclosed US$1.7bn across fund and related accounts. At announcement the fund had deployed roughly half its capital across 26 deals.

**Exposure.** Secondary transaction comparables.

**Next check.** Identify disclosed transactions and distinguish LP sales, continuation vehicles and asset-level equity transfers.

[Source](https://stepstonegroupinc.gcs-web.com/news-releases/news-release-details/stepstone-group-closes-its-infrastructure-secondaries-fund)

### Masterworks PPEX venue

United States · secondary venue

Issuer filing discloses a planned end to trading through PPEX. Verify effective date and successor arrangements by issuer.

**Exposure.** Fractional art liquidity.

**Next check.** Record actual completed trades, transfer windows, fees and settlement constraints.

[Source](https://www.sec.gov/Archives/edgar/data/1956601/000149315226032429/form1-u.htm)

### Art Basel and UBS global art market

Global · market benchmark

2026 report estimates 2025 global sales of US$59.6bn, up 4%.

**Exposure.** Cross-asset hypothesis baseline.

**Next check.** Separate auction and dealer sales, turnover and prices. Track repeat sales net of fees and shifts in object mix.

[Source](https://theartmarket.artbasel.com/the-art-market-2026/global-sales)

### China Belt and Road activity

Global · market benchmark

H1 2026 tracker estimates construction engagement of US$76.5bn and investment of US$49.8bn.

**Exposure.** Chinese construction and equity roles.

**Next check.** Compare count, scope and concentration of signed awards, executed projects, disbursements and operating rights.

[Source](https://greenfdc.org/chinas-investment-and-construction-engagement-in-the-belt-and-road-initiative-bri-2026-h1/)

### World Bank Private Participation in Infrastructure

Global · market benchmark

Reported 2025 commitments of US$71.7bn across 221 projects in covered low- and middle-income economies.

**Exposure.** Global PPP commitments.

**Next check.** Use country and sector coverage metadata. Establish base rates for deal closings and compare regional financing mixes.

[Source](https://ppi.worldbank.org/en/ppi)
