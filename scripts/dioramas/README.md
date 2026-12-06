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
- Project models use one size unit: 7.5% of the frame width, and each model has an amber ring around it so
  it stands out from the landscape. A model that would crowd a higher-priority neighbour or not fit on the
  coast is tried at 85%, then at 73% (the earlier 5.5% size), before it is left to the report.
  Airports, plants and new-city models must sit fully on mapped land (moved inland by no more than before,
  otherwise left to the report). Port quays are put
  on the mapped shore with the ship on water. Rail and road sections follow the route bearing and must sit on
  land. Models that would overlap a higher-priority model at country scale, market and portfolio records,
  and buried tunnels without a sourced portal stay in the report only.

## Run

```
pip install bpy==5.3.0 rasterio pyproj shapely scipy pillow
npm pack world-atlas@2.0.2  # unpack to $GEO_DIR/package
# Natural Earth lakes and minor islands geojson in $GEO_DIR, plus keys.json (ESA bucket listings)
python3 run_all.py prep --jobs 2
python3 run_all.py render --samples 48
python3 publish.py
node check_site.js http://localhost:8000/ /tmp/checks
```
