# Country diorama checklist

45 of 45 countries load their own rendered miniature in the report at desktop (1280 px) and narrow (390 px) widths.

Columns 1 and 5 come from `check_site.js`, which opens every report in Chromium: the image file is the country's own WebP and decodes at
1600×1000, the report lists every record for that country, **View mapped terrain** switches to the mapped canvas and back, and **Back to globe**
closes the report. Columns 2 to 4 are a visual review of every full-size render against the same Natural Earth outline, coastline and
lakes the site's mapped view uses (the render is built on them, so differences would come from rendering, not data).

Legend: 1 image loads (shown width desktop / narrow) · 2 shape, coastline, neighbours and islands agree with the mapped view ·
3 outline clear over land and water · 4 project models in the right setting and to the shared scale rule · 5 report, mapped view and Back to globe work.

| Country | 1 Image | 2 Geography | 3 Border | 4 Models (record ids) | 5 Report | In the report only | Review notes and exceptions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Angola | ✓ 942px / 326px | ✓ | ✓ | ✓ lobito | ✓ | — | Outline includes Cabinda at top left. Lobito rail section runs inland from the coast at Lobito. (inset: Lobito Corridor railway) |
| Australia | ✓ 942px / 326px | ✓ | ✓ | ✓ darwin, snowy2, srl | ✓ | wsi, art-au | Mainland, Tasmania and nearby islands; Macquarie Island left out of frame. Darwin quay on the mapped shore, Snowy 2.0 in the Snowy Mountains, Suburban Rail Loop section north-east of Melbourne. (1 far-flung part(s) outside frame; inset: Port of Darwin) |
| Austria | ✓ 942px / 326px | ✓ | ✓ | ✓ brenner | ✓ | — | Landlocked: neighbouring land continues on every side. Brenner Base Tunnel shown as its north portal at Innsbruck (Sill gorge); the short approach section climbs steep, exaggerated terrain, so the train reads almost upright in the close-up. (inset: Brenner Base Tunnel) |
| Brazil | ✓ 942px / 326px | ✓ | ✓ | ✓ santos-tunnel | ✓ | — | Whole country framed; Fernando de Noronha visible. Santos-Guaruja tunnel shown as a portal section at Santos. (inset: Santos-Guaruja immersed tunnel) |
| Canada | ✓ 942px / 326px | ✓ | ✓ | ✓ lng-canada, gordie-howe | ✓ | — | Arctic islands, Great Lakes and neighbouring Alaska and Greenland agree with the mapped view. LNG Canada at Kitimat; Gordie Howe bridge at Windsor. (inset: LNG Canada) |
| China | ✓ 942px / 326px | ✓ | ✓ | ✓ medog | ✓ | ck-ports, evergrande, art-cn | Outline follows Natural Earth (Taiwan drawn as a separate country, as on the site). Medog hydropower dam on the Yarlung Tsangpo. (inset: Yarlung Tsangpo (Medog) hydropower project) |
| Colombia | ✓ 942px / 326px | ✓ | ✓ | ✓ bogota-metro | ✓ | — | Andes ranges and both coasts match the mapped view. Bogota Metro section in the Bogota savanna. (inset: Bogota Metro Line 1) |
| Côte d'Ivoire | ✓ 942px / 326px | ✓ | ✓ | ✓ abidjan-metro | ✓ | — | Lakes and coastal lagoons match. Abidjan Metro section on the coast at Abidjan. (inset: Abidjan Metro Line 1) |
| Denmark | ✓ 942px / 326px | ✓ | ✓ | ✓ fehmarn | ✓ | — | Jutland, Funen, Zealand, Lolland-Falster and Bornholm all in frame; Faroe Islands and Greenland are separate countries in Natural Earth. Fehmarnbelt shown as the Rodbyhavn portal section on Lolland. (inset: Fehmarnbelt tunnel) |
| Egypt | ✓ 942px / 326px | ✓ | ✓ | ✓ egypt-cap | ✓ | — | Nile valley, Sinai and Lake Nasser match. New Administrative Capital towers east of Cairo. (inset: New Administrative Capital and its Chinese-built CBD) |
| Ethiopia | ✓ 942px / 326px | ✓ | ✓ | ✓ gerd, addis-dji | ✓ | — | Landlocked: land continues into Eritrea, Djibouti, Somalia, Kenya, Sudans. GERD dam near the Sudan border; Addis-Djibouti rail section. (inset: Grand Ethiopian Renaissance Dam) |
| France | ✓ 942px / 326px | ✓ | ✓ | ✓ gpe | ✓ | art-fr | Metropolitan France and Corsica; overseas regions left out of frame. Grand Paris Express section in Paris. (11 far-flung part(s) outside frame; inset: Grand Paris Express) |
| Germany | ✓ 942px / 326px | ✓ | ✓ | ✓ none | ✓ | vonovia, art-de | Only market and portfolio records, so no project models; all in the report. |
| Greece | ✓ 942px / 326px | ✓ | ✓ | ✓ piraeus | ✓ | — | Islands and Crete agree with the mapped view. Piraeus quay on the mapped shore with a ship in the Saronic Gulf. (inset: Piraeus Port) |
| India | ✓ 942px / 326px | ✓ | ✓ | ✓ vizhinjam, mahsr, del-mum-exp | ✓ | navi-mumbai, art-in | Outline follows Natural Earth as on the site. Vizhinjam port at the southern tip, Mumbai-Ahmedabad rail and Delhi-Mumbai Expressway sections. Navi Mumbai airport left to the report because the airport model would have to sit far from the site. (inset: Vizhinjam International Seaport) |
| Indonesia | ✓ 942px / 326px | ✓ | ✓ | ✓ nusantara, whoosh | ✓ | — | Whole archipelago framed. Nusantara on East Kalimantan; Jakarta-Bandung rail on Java. (inset: Nusantara new capital) |
| Iraq | ✓ 942px / 326px | ✓ | ✓ | ✓ dev-road | ✓ | — | Tigris-Euphrates lakes and the Gulf coast match. Development Road section on its Basra to Turkey bearing. (inset: Iraq Development Road) |
| Italy | ✓ 942px / 326px | ✓ | ✓ | ✓ lyon-turin | ✓ | — | Peninsula, Sicily and Sardinia match; Lyon-Turin shown as the Susa portal section. (inset: Lyon-Turin rail tunnel) |
| Japan | ✓ 942px / 326px | ✓ | ✓ | ✓ maglev | ✓ | tokyo-offices, art-jp | Main islands framed; the Ryukyu and Ogasawara chains are left out of frame (listed). Chuo maglev section west of Tokyo. (35 far-flung part(s) outside frame; inset: Chuo Shinkansen maglev) |
| Kenya | ✓ 942px / 326px | ✓ | ✓ | ✓ sgr | ✓ | — | Lake Victoria, Lake Turkana and the coast match. SGR section on the Mombasa-Nairobi bearing. (inset: Mombasa-Nairobi Standard Gauge Railway) |
| Kuwait | ✓ 942px / 326px | ✓ | ✓ | ✓ mubarak | ✓ | — | Bubiyan and Failaka islands match. Mubarak Al-Kabeer port on Bubiyan with a ship in adjacent water. (inset: Mubarak Al-Kabeer Port, phase 1) |
| Laos | ✓ 942px / 326px | ✓ | ✓ | ✓ laos-rail | ✓ | — | Landlocked: land continues into all neighbours. Laos-China rail section on its north-south bearing. (inset: Laos-China Railway) |
| Lithuania | ✓ 942px / 326px | ✓ | ✓ | ✓ rail-baltica | ✓ | — | Curonian Spit and lagoon visible; the lagoon shows a hard shallow-water colour edge from the depth data. Rail Baltica section between Kaunas and Panevezys. (inset: Rail Baltica) |
| Malaysia | ✓ 942px / 326px | ✓ | ✓ | ✓ forest-city, ecrl | ✓ | — | Peninsular and East Malaysia both framed. ECRL section on the east coast; Forest City at the Johor shore. (inset: Forest City) |
| Mexico | ✓ 942px / 326px | ✓ | ✓ | ✓ tren-maya, interoceanic | ✓ | mx-industrial, art-mx | Baja California, Yucatan and both coasts match. Tren Maya and Interoceanic Corridor sections. (inset: Tren Maya) |
| Morocco | ✓ 942px / 326px | ✓ | ✓ | ✓ none | ✓ | art-ma | Natural Earth (world-atlas) draws Morocco including Western Sahara, with Western Sahara also outlined thinly; this matches the site's mapped view. No physical project records. |
| Mozambique | ✓ 942px / 326px | ✓ | ✓ | ✓ moz-lng | ✓ | — | Coast, Lake Malawi and Madagascar match. Mozambique LNG on the Cabo Delgado coast. (inset: Mozambique LNG) |
| Nigeria | ✓ 942px / 326px | ✓ | ✓ | ✓ lekki, lagos-calabar | ✓ | dangote, eko | Coast, Niger delta and Lake Chad match. Lekki port and Lagos-Calabar highway; Dangote refinery and Eko Atlantic are too close to Lekki at country scale and stay in the report. (inset: Lekki Deep Sea Port) |
| Pakistan | ✓ 942px / 326px | ✓ | ✓ | ✓ gwadar | ✓ | — | Outline follows Natural Earth as on the site. Gwadar port on the Makran coast. (inset: Gwadar Port and CPEC) |
| Panama | ✓ 942px / 326px | ✓ | ✓ | ✓ panama | ✓ | — | Isthmus, Gulf of Panama and islands match. Rio Indio dam west of the canal. (inset: Panama Canal water project) |
| Peru | ✓ 942px / 326px | ✓ | ✓ | ✓ chancay | ✓ | lima-metro2 | Andes, Lake Titicaca and the coast match. Chancay port north of Lima; Lima Metro Line 2 is too close at country scale and stays in the report. (inset: Chancay Port) |
| Philippines | ✓ 942px / 326px | ✓ | ✓ | ✓ nscr | ✓ | — | Main island groups framed; a few far islets are left out of frame (listed). North-South Commuter Railway on Luzon. (inset: North-South Commuter Railway, Manila) |
| Qatar | ✓ 942px / 326px | ✓ | ✓ | ✓ none | ✓ | art-gulf | Peninsula, Bahrain and the Saudi coast match. Art market record only, so no project model. |
| Saudi Arabia | ✓ 942px / 326px | ✓ | ✓ | ✓ ksia, neom | ✓ | riyadh-metro | Red Sea and Gulf coasts match. King Salman airport at Riyadh and NEOM in the north-west; Riyadh Metro is too close to the airport at country scale and stays in the report. (inset: King Salman International Airport) |
| Serbia | ✓ 942px / 326px | ✓ | ✓ | ✓ bud-bel | ✓ | — | Landlocked. Natural Earth draws Kosovo as a separate country, as the site does. Budapest-Belgrade rail section north of Belgrade. (inset: Budapest-Belgrade railway) |
| Singapore | ✓ 942px / 326px | ✓ | ✓ | ✓ tuas | ✓ | art-sg | Natural Earth 1:10m coastline is coarser than today's reclaimed shore; reclaimed land seen by ESA WorldCover 2021 is shown attached to it. Tuas Port sits at its recorded point on the newest reclamation, which is not yet land in the 2021 data, so the port's plinth stands in the water there. (inset: Tuas Port) |
| South Africa | ✓ 942px / 326px | ✓ | ✓ | ✓ none | ✓ | art-za | Lesotho and Eswatini outlined as separate countries. Art market record only, so no project model. (2 far-flung part(s) outside frame) |
| South Korea | ✓ 942px / 326px | ✓ | ✓ | ✓ gtx | ✓ | art-kr | Islands and Jeju match. GTX section through Seoul. (1 far-flung part(s) outside frame; inset: Seoul GTX express rail) |
| Sri Lanka | ✓ 942px / 326px | ✓ | ✓ | ✓ hambantota, port-city | ✓ | — | Island and the Indian coast across the Palk Strait match. Hambantota port in the south; Colombo Port City on the west coast. (inset: Hambantota Port) |
| Switzerland | ✓ 942px / 326px | ✓ | ✓ | ✓ none | ✓ | art-ch | Landlocked; lakes match. Art market record only, so no project model. |
| Tanzania | ✓ 942px / 326px | ✓ | ✓ | ✓ tazara, tz-sgr | ✓ | — | Lakes Victoria, Tanganyika and Malawi and Zanzibar match. TAZARA and SGR sections. (inset: TAZARA railway upgrade) |
| United Arab Emirates | ✓ 942px / 326px | ✓ | ✓ | ✓ al-maktoum | ✓ | dubai-hsr, dubai-re | Gulf coast, islands and the Musandam (Oman) area match. Al Maktoum airport south-west of Dubai; Dubai High Speed Rail is too close at country scale and stays in the report. (inset: Al Maktoum International Airport expansion) |
| United Kingdom | ✓ 942px / 326px | ✓ | ✓ | ✓ sizewell, hs2 | ✓ | art-uk | Great Britain, Northern Ireland and Shetland match. Sizewell C on the Suffolk coast; HS2 section at Birmingham. (1 far-flung part(s) outside frame; inset: Sizewell C nuclear plant) |
| United States of America | ✓ 942px / 326px | ✓ | ✓ | ✓ stargate, hudson-yards, cahsr, brightline-w | ✓ | jfk-t1, hudson, safe-harbor, art-us | Lower 48 states framed; Alaska and Hawaii are left out of frame (listed). Stargate data center at Abilene, Hudson Yards towers in New York, California HSR and Brightline West sections. JFK Terminal One stays in the report because the airport model cannot sit on Long Island at this scale; the Hudson tunnel is too close to Hudson Yards. (166 far-flung part(s) outside frame; inset: Stargate data center, Abilene) |
| Vietnam | ✓ 942px / 326px | ✓ | ✓ | ✓ long-thanh | ✓ | vn-hsr | Coast, Mekong delta and Hainan match. Long Thanh airport east of Ho Chi Minh City. The high-speed rail record's coordinate (106.0, 16.5) falls in Laos, so it is not depicted until the coordinate is checked. (inset: Long Thanh International Airport) |
