# Country dioramas

One rendered miniature per tracked country, shown above the country report. The images are made offline;
the site itself stays a static page with no build step.

## What controls what

| Part of the image | Source |
| --- | --- |
| Country outline, coastline, neighbours, islands | Natural Earth 1:10m via `world-atlas` countries-10m (the site's mapped view uses the same source at 1:50m) |
| Lakes | Natural Earth 1:10m lakes |
| Elevation and sea depth | Terrain Tiles (Terrarium), AWS open data |
| Surface colour | ESA WorldCover 2021 Sentinel-2 cloud-free composite (contains modified Copernicus Sentinel data) |
| Forest, scrub and built-up areas (tree and building models) | ESA WorldCover 2021 land cover |
| Project models | `data/assets.json` coordinates; line bearings and tunnel portals in `bearings.json` with their sources |

Reclaimed land counts as land only where ESA WorldCover 2021 sees land that is attached to the mapped coast
(within 5 km). Disputed boundaries follow Natural Earth, as the rest of the site does.

## Rules used in every country

- Camera 50° above the horizon, looking north, framed so the selected country fills about 84% of the frame.
  Far-flung territories are left out of the frame and listed in `coverage.json` (`parts_outside_frame`).
- Vertical exaggeration grows with the square root of the frame width and is capped so the highest
  ranges stay under about 4.5% of the frame.
- Project models use one size unit: 15% of the frame width (ports 72% and airports 85% of that, so coastlines stay
  readable), each with an amber ring. A model that would crowd a higher-priority neighbour or not fit on the coast
  is tried smaller (down to 55%) or as a shorter route section, and an earlier line model may be shortened to make
  room, before a record is left to the report. Framing still uses the earlier 7.5% allowance, so terrain and camera
  do not change with model size.
- Context infrastructure, drawn smaller and without rings, comes from Natural Earth 1:10m: railways (scalerank 8 or
  better) and major highways up to about 2 and 2.5 frame widths of length, most important first; up to four main
  ports (with a ship on water, not on small islands) and four major airports; and the three largest cities over
  300,000 people as skylines. Trains and lorries run on the longest lines. Trees are cleared along these lines and
  inside cities.
- Airports, plants and new-city models must sit fully on mapped land (moved inland by no more than before,
  otherwise left to the report). Port quays are put
  on the mapped shore with the ship on water. Rail and road sections follow the route bearing and must sit on
  land. Models that would overlap a higher-priority model at country scale, market and portfolio records,
  and buried tunnels without a sourced portal stay in the report only.

## Run

```
pip install bpy==5.3.0 rasterio pyproj shapely scipy pillow
npm pack world-atlas@2.0.2  # unpack to $GEO_DIR/package
# Natural Earth 10m geojson in $GEO_DIR: lakes, minor islands, roads, railroads, ports, airports, populated_places_simple; plus keys.json (ESA bucket listings)
python3 run_all.py prep --jobs 2
python3 run_all.py render --samples 48
python3 publish.py
node check_site.js http://localhost:8000/ /tmp/checks
```
