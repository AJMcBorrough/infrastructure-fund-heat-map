"""Prepare the mapped inputs for one country's miniature render.

Usage: python3 -I prep.py "Country name" OUTDIR

Everything that controls geography comes from mapped data:
  * country boundaries and coastline: Natural Earth 1:10m (world-atlas countries-10m),
    the same source the site's mapped view uses at 1:50m
  * lakes: Natural Earth 1:10m lakes
  * elevation and sea depth: Mapzen/Tilezen Terrarium tiles (AWS open data)
  * surface colour: ESA WorldCover 2021 Sentinel-2 cloud-free composite (AWS open data)
  * forest and built-up areas: ESA WorldCover 2021 land cover (AWS open data)
The script writes rasters (height, colour, masks) plus a JSON scene description
that render.py turns into a Blender scene.
"""
import io, json, math, os, sys, concurrent.futures as cf, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import shapely
from shapely.geometry import shape, Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import transform as stransform, unary_union
from pyproj import Transformer
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
os.environ.setdefault('CPL_VSIL_CURL_ALLOWED_EXTENSIONS', '.tif')
os.environ.setdefault('GDAL_HTTP_MERGE_CONSECUTIVE_RANGES', 'YES')
os.environ.setdefault('GDAL_HTTP_MULTIPLEX', 'YES')
import rasterio
from rasterio.enums import Resampling

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
GEO = os.environ.get('GEO_DIR', '/tmp/geo')
CACHE = os.environ.get('TILE_CACHE', '/tmp/tilecache')
# model unit as a share of frame width: one size rule for every country's project models
MODEL_UNIT = float(os.environ.get('MODEL_UNIT', '0.15'))
# framing keeps the 7.5% allowance AJ approved, so terrain and camera stay exactly as they are
FRAME_UNIT = 0.075
os.makedirs(CACHE, exist_ok=True)

ELEV_DEG = 50.0          # camera elevation above the horizon
HFOV = math.radians(34)  # horizontal field of view
W_PX, H_PX = 1600, 1000  # render size
FILL = 0.84              # share of the frame the country may fill

# ---------------------------------------------------------------- vectors
def topo_features(path, obj):
    d = json.load(open(path))
    sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
    arcs = []
    for a in d['arcs']:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    def ring(r):
        pts = []
        for i in r:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += a if not pts else a[1:]
        # unwrap rings that cross the antimeridian so they stay continuous
        out = []
        for x, y in pts:
            if out:
                while x - out[-1][0] > 180: x -= 360
                while x - out[-1][0] < -180: x += 360
            out.append((x, y))
        return out
    out = {}
    for g in d['objects'][obj]['geometries']:
        def mk(p):
            rs = [ring(r) for r in p]
            rs = [r for r in rs if len(r) >= 4]
            return Polygon(rs[0], rs[1:]) if rs and rs[0] is not None else None
        if g['type'] == 'Polygon':
            geom = mk(g['arcs'])
        elif g['type'] == 'MultiPolygon':
            geom = MultiPolygon([q for q in (mk(p) for p in g['arcs']) if q is not None])
        else:
            continue
        if geom is None: continue
        name = g['properties'].get('name', str(len(out)))
        out[name] = shapely.make_valid(geom) if not geom.is_valid else geom
    return out

_COUNTRIES = None
def countries():
    global _COUNTRIES
    if _COUNTRIES is None:
        _COUNTRIES = topo_features(f'{GEO}/package/countries-10m.json', 'countries')
    return _COUNTRIES

def geojson_geoms(path):
    d = json.load(open(path))
    out = []
    for f in d['features']:
        try:
            g = shape(f['geometry'])
            if not g.is_valid: g = shapely.make_valid(g)
            out.append((f['properties'], g))
        except Exception:
            pass
    return out

from shapely import affinity
def wrapped(g, bb):
    """Parts of g inside bb, trying the copies shifted by a full turn of longitude."""
    out = []
    for dx in (0, 360, -360):
        h = affinity.translate(g, xoff=dx) if dx else g
        if h.intersects(bb):
            i = h.intersection(bb)
            if not i.is_empty: out.append(i)
    return unary_union(out) if out else None

def polys(g):
    if g.geom_type == 'Polygon': return [g]
    if hasattr(g, 'geoms'):
        r = []
        for x in g.geoms: r += polys(x)
        return r
    return []

def select_parts(name, assets):
    """Main landmass plus nearby islands; far-flung territories are listed as exceptions."""
    g = countries()[name]
    def area(p):  # approximate true area, so high-latitude parts are not overweighted
        return p.area * math.cos(math.radians(p.representative_point().y))
    parts = sorted(polys(g), key=lambda p: -area(p))
    main = parts[0]
    minx, miny, maxx, maxy = unary_union([p for p in parts if area(p) > 0.25 * area(main)]).bounds
    w, h = maxx - minx, maxy - miny
    pad = max(w, h) * 0.25 + 0.5
    zone = box(minx - pad, miny - pad, maxx + pad, maxy + pad)
    keep, drop = [], []
    for p in parts:
        near_asset = any(p.distance(Point(a['lon'], a['lat'])) < 0.5 for a in assets)
        # sizeable islands a little further out (1-10% of the main landmass, e.g. Bornholm) stay in frame too
        big_near = 0.01 <= area(p) / area(main) < 0.10 and zone.buffer(pad * 2).contains(p.representative_point())
        (keep if zone.contains(p.representative_point()) or near_asset or big_near else drop).append(p)
    return MultiPolygon(keep), drop

# ---------------------------------------------------------------- projection
class Proj:
    def __init__(self, lon0, lat0):
        crs = f'+proj=laea +lat_0={lat0} +lon_0={lon0} +R=6371000 +units=km +no_defs'
        self.fwd = Transformer.from_crs('EPSG:4326', crs, always_xy=True)
        self.inv = Transformer.from_crs(crs, 'EPSG:4326', always_xy=True)
    def geom(self, g):
        return stransform(lambda x, y, z=None: self.fwd.transform(x, y), g)
    def xy(self, lon, lat):
        return self.fwd.transform(lon, lat)

# ---------------------------------------------------------------- camera
def cam_basis(elev):
    a = math.radians(elev)
    f = np.array([0.0, math.cos(a), -math.sin(a)])
    r = np.array([1.0, 0.0, 0.0])
    u = np.cross(r, f)
    return f, r, u

def project(P, C, elev):
    f, r, u = cam_basis(elev)
    v = P - C
    zc = v @ f
    t = math.tan(HFOV / 2)
    return (v @ r) / zc / t, (v @ u) / zc / (t * H_PX / W_PX)

def fit_camera(pts, elev):
    """Place the camera so the outline fills FILL of the frame, north up."""
    f, r, u = cam_basis(elev)
    T = np.array([pts[:, 0].mean(), pts[:, 1].mean(), 0.0])
    span = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]))
    d = span * 1.6
    for _ in range(40):
        C = T - f * d
        x, y = project(pts, C, elev)
        ex = max(np.abs(x).max(), np.abs(y).max())
        cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
        # shift target on the ground plane to centre the outline
        t = math.tan(HFOV / 2)
        T = T + r * cx * d * t * 0.9 + np.array([0, 1, 0]) * cy * d * t * H_PX / W_PX * 0.9 / math.sin(math.radians(elev))
        d = d * (ex / FILL) ** 0.8
    C = T - f * d
    return T, C, d

def ex_x(x): return np.abs(x).max()
def ex_y(y): return np.abs(y).max()

def ground_footprint(C, elev):
    f, r, u = cam_basis(elev)
    t = math.tan(HFOV / 2); tv = t * H_PX / W_PX
    out = []
    for sx in (-1.08, 1.08):
        for sy in (-1.08, 1.08):
            dvec = f + r * sx * t + u * sy * tv
            k = -C[2] / dvec[2]
            out.append(C + dvec * k)
    return np.array(out)

# ---------------------------------------------------------------- rasters
def fetch(url, path):
    if os.path.exists(path): return path
    import time
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            open(path + '.tmp', 'wb').write(data); os.replace(path + '.tmp', path)
            return path
        except Exception:
            time.sleep(1 + attempt * 2)
    return None

def terrarium(lonlat_bounds, deg_px, zmax=12):
    """Mosaic Terrarium tiles covering the bounds; returns a sampler(lon, lat) -> metres."""
    lo0, la0, lo1, la1 = lonlat_bounds
    la0, la1 = max(la0, -84), min(la1, 84)
    # zoom so that one tile pixel is about one requested pixel
    z = int(np.clip(round(math.log2(360 / (256 * deg_px))), 1, zmax))
    def tx(lon, z): return (lon + 180) / 360 * 2 ** z
    def ty(lat, z):
        s = math.radians(lat)
        return (1 - math.log(math.tan(s) + 1 / math.cos(s)) / math.pi) / 2 * 2 ** z
    while True:
        x0, x1 = int(tx(lo0, z)), int(tx(lo1, z))
        y0, y1 = int(ty(la1, z)), int(ty(la0, z))
        if (x1 - x0 + 1) * (y1 - y0 + 1) <= 900 or z <= 1: break
        z -= 1
    n = 2 ** z
    mosaic = np.full(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.nan, np.float32)
    jobs = {}
    with cf.ThreadPoolExecutor(12) as ex:
        for X in range(x0, x1 + 1):
            for Y in range(y0, y1 + 1):
                url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{X % n}/{Y}.png'
                jobs[ex.submit(fetch, url, f'{CACHE}/t{z}_{X % n}_{Y}.png')] = (X, Y)
        for fu in cf.as_completed(jobs):
            X, Y = jobs[fu]; p = fu.result()
            if not p: continue
            a = np.asarray(Image.open(p).convert('RGB'), np.float32)
            h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
            mosaic[(Y - y0) * 256:(Y - y0 + 1) * 256, (X - x0) * 256:(X - x0 + 1) * 256] = h
    missing = np.isnan(mosaic)
    if missing.any():
        print(' terrarium: filling', int(missing.sum() / 65536), 'missing tiles from neighbours', flush=True)
        idx = ndimage.distance_transform_edt(missing, return_distances=False, return_indices=True)
        mosaic = mosaic[tuple(idx)]
    def sample(lon, lat):
        px = (tx_arr(lon, z) - x0) * 256 - 0.5
        py = (ty_arr(lat, z) - y0) * 256 - 0.5
        return ndimage.map_coordinates(mosaic, [py, px], order=1, mode='nearest')
    return sample, z

def tx_arr(lon, z): return (np.asarray(lon) + 180) / 360 * 2 ** z
def ty_arr(lat, z):
    s = np.radians(np.clip(lat, -85, 85))
    return (1 - np.log(np.tan(s) + 1 / np.cos(s)) / np.pi) / 2 * 2 ** z

KEYS = json.load(open(f'{GEO}/keys.json'))
RGB_KEYS = {os.path.basename(k).split('_')[5]: k for k in KEYS['rgb']}
MAP_KEYS = {os.path.basename(k).split('_')[5]: k for k in KEYS['map']}

def tile_name(lat, lon):
    return f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}"

def read_tile(url, n, bands, cache, resampling):
    if os.path.exists(cache):
        try:
            return np.load(cache)
        except Exception:
            os.remove(cache)
    try:
        with rasterio.open('/vsicurl/' + url) as d:
            a = d.read(bands, out_shape=(len(bands), n, n), resampling=resampling)
        np.save(cache + '.tmp.npy', a); os.replace(cache + '.tmp.npy', cache)
        return a
    except Exception:
        return None

def esa_mosaic(kind, bounds, deg_px):
    """Mosaic ESA WorldCover tiles. kind 'rgb' (1 deg tiles) or 'map' (3 deg tiles)."""
    lo0, la0, lo1, la1 = bounds
    step = 1 if kind == 'rgb' else 3
    keys = RGB_KEYS if kind == 'rgb' else MAP_KEYS
    host = 'esa-worldcover-s2' if kind == 'rgb' else 'esa-worldcover'
    full = 12000 if kind == 'rgb' else 36000
    ovs = [16, 8, 4, 2] if kind == 'rgb' else [64, 32, 16, 8, 4]
    want = step / deg_px
    n = int(np.clip(math.ceil(want * 1.1), 8, full // ovs[-1]))
    n = min(n, 3000)
    a0 = math.floor(la0 / step) * step; o0 = math.floor(lo0 / step) * step
    rows = int(math.ceil((la1 - a0) / step)); cols = int(math.ceil((lo1 - o0) / step))
    nb = 3 if kind == 'rgb' else 1
    dtype = np.float32 if kind == 'rgb' else np.uint8
    mosaic = np.zeros((nb, rows * n, cols * n), dtype)
    have = np.zeros((rows * n, cols * n), bool)
    jobs = {}
    with cf.ThreadPoolExecutor(32) as ex:
        for i in range(rows):
            for j in range(cols):
                lat = a0 + i * step; lon = o0 + j * step
                lonw = ((lon + 180) % 360) - 180
                k = keys.get(tile_name(lat, lonw))
                if not k: continue
                url = f'https://{host}.s3.eu-central-1.amazonaws.com/{k}'
                bands = [1, 2, 3] if kind == 'rgb' else [1]
                rs = Resampling.average if kind == 'rgb' else Resampling.mode
                jobs[ex.submit(read_tile, url, n, bands, f'{CACHE}/{kind}_{tile_name(lat, lonw)}_{n}.npy', rs)] = (i, j)
        for fu in cf.as_completed(jobs):
            i, j = jobs[fu]; a = fu.result()
            if a is None: continue
            r0 = (rows - 1 - i) * n
            mosaic[:, r0:r0 + n, j * n:(j + 1) * n] = a
            have[r0:r0 + n, j * n:(j + 1) * n] = True
    top = a0 + rows * step
    def sample(lon, lat, order=1):
        px = (np.asarray(lon) - o0) / step * n - 0.5
        py = (top - np.asarray(lat)) / step * n - 0.5
        out = [ndimage.map_coordinates(mosaic[b].astype(np.float32), [py, px], order=order, mode='nearest') for b in range(nb)]
        hv = ndimage.map_coordinates(have.astype(np.float32), [py, px], order=0, mode='constant')
        return np.stack(out), hv > 0.5
    return sample, len(jobs)

# ---------------------------------------------------------------- rasterising
def raster_polys(geoms, xform, size, ss=2):
    """Antialiased coverage of shapely polygons (already projected) on the scene grid."""
    W, H = size
    img = Image.new('L', (W * ss, H * ss), 0)
    dr = ImageDraw.Draw(img)
    for g in geoms:
        for p in polys(g):
            ext = [xform(x, y, ss) for x, y in p.exterior.coords]
            if len(ext) >= 3: dr.polygon(ext, fill=255)
            for hole in p.interiors:
                hp = [xform(x, y, ss) for x, y in hole.coords]
                if len(hp) >= 3: dr.polygon(hp, fill=0)
    if ss > 1: img = img.resize((W, H), Image.BOX)
    return np.asarray(img, np.float32) / 255

def lines_px(geom, xform):
    out = []
    for p in polys(geom):
        for ring in [p.exterior] + list(p.interiors):
            out.append([xform(x, y, 1) for x, y in ring.coords])
    return out

# ---------------------------------------------------------------- assets
REPORT_ONLY = {'Auctions and dealers', 'Auctions', 'Fairs', 'Fairs and auctions', 'Auctions and fairs',
               'Residential', 'Office', 'Logistics', 'Marinas'}

def model_kind(a):
    s = a['sub']; n = a['name'].lower()
    if s in REPORT_ONLY: return None, 'Market or portfolio record with no single physical site to depict'
    if 'global ports sale' in n: return None, 'Corporate sale of a global port portfolio, not one site'
    if s == 'Tunnel' or 'tunnel' in n: return 'tunnel', ''
    if s == 'Port': return 'port', ''
    if s == 'Airport': return 'airport', ''
    if s in ('Rail', 'Rail and road', 'Rail and ports', 'Road'):
        return ('road' if s == 'Road' else 'rail'), ''
    if s == 'Metro': return 'metro', ''
    if s == 'Tunnel' or 'tunnel' in n: return 'tunnel', ''
    if s == 'Bridge': return 'bridge', ''
    if s == 'Canal': return 'dam', ''
    if s == 'Energy':
        if 'lng' in n: return 'lng', ''
        if 'refinery' in n: return 'refinery', ''
        if 'nuclear' in n: return 'nuclear', ''
        if 'hydro' in n or 'dam' in n: return 'dam', ''
        return 'plant', ''
    if s in ('New city', 'Mixed use'): return 'towers', ''
    if s == 'Data center': return 'datacenter', ''
    return None, 'No model type for this record'

def priority(kind):
    return {'airport': 0, 'port': 1, 'dam': 2, 'lng': 2, 'refinery': 2, 'nuclear': 2, 'towers': 3, 'bridge': 3,
            'datacenter': 3, 'rail': 4, 'metro': 5, 'road': 5, 'tunnel': 6}.get(kind, 9)

# bearings (degrees clockwise from north) of short line sections, from the route's mapped end points
BEARINGS = json.load(open(os.path.join(HERE, 'bearings.json')))

def bearing(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2); dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2); x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

# ---------------------------------------------------------------- main
def main(name, outdir):
    os.makedirs(outdir, exist_ok=True)
    allassets = json.load(open(f'{REPO}/data/assets.json'))['assets']
    assets = [a for a in allassets if a['country'] == name]
    sel, dropped = select_parts(name, assets)
    c = sel.centroid if sel.area > 0 else sel.representative_point()
    lon0, lat0 = round(sel.bounds[0] / 2 + sel.bounds[2] / 2, 3), round(sel.bounds[1] / 2 + sel.bounds[3] / 2, 3)
    P = Proj(lon0, lat0)
    selp = P.geom(sel)
    # outline points for framing (densified so long straight borders count)
    pts = []
    for p in polys(selp):
        ring = p.exterior.segmentize(max(1.0, math.sqrt(p.area) / 50))
        pts += list(ring.coords)
    pts = np.array([[x, y, 0.0] for x, y in pts])
    T, C, dist = fit_camera(pts, ELEV_DEG)
    # keep every project model (about 0.7 model units around its site) inside the frame too
    u_est = 2 * dist * math.tan(HFOV / 2) * FRAME_UNIT
    extra = []
    for a in assets:
        if model_kind(a)[0] and sel.buffer(0.35).contains(Point(a['lon'], a['lat'])):
            ax, ay = P.xy(a['lon'], a['lat'])
            extra += [[ax + dx * u_est, ay + dy * u_est, 0.0] for dx in (-0.8, 0, 0.8) for dy in (-0.8, 0, 0.8)]
    if extra:
        allp = np.vstack([pts, np.array(extra)])
        x_, y_ = project(allp, C, ELEV_DEG)
        if max(np.abs(x_).max(), np.abs(y_).max()) > FILL + 0.02:
            T, C, dist = fit_camera(allp, ELEV_DEG)
    foot = ground_footprint(C, ELEV_DEG)
    gx0, gy0 = foot[:, 0].min(), foot[:, 1].min()
    gx1, gy1 = foot[:, 0].max(), foot[:, 1].max()
    span = gx1 - gx0
    # frame width on the ground at the target distance
    S = 2 * dist * math.tan(HFOV / 2)
    TEX_W = 4096
    TEX_H = int(round(TEX_W * (gy1 - gy0) / span))
    if TEX_H > 4096:
        TEX_H = 4096; TEX_W = int(round(4096 * span / (gy1 - gy0)))
    km_px = span / TEX_W
    def xform(x, y, ss):
        return ((x - gx0) / km_px * ss, (gy1 - y) / km_px * ss)
    # lon/lat of every texture pixel
    xs = gx0 + (np.arange(TEX_W) + 0.5) * km_px
    ys = gy1 - (np.arange(TEX_H) + 0.5) * km_px
    XX, YY = np.meshgrid(xs, ys)
    LON, LAT = P.inv.transform(XX, YY)
    LON = np.where(LON - lon0 > 180, LON - 360, np.where(LON - lon0 < -180, LON + 360, LON))
    bounds = (float(LON.min()), float(LAT.min()), float(LON.max()), float(LAT.max()))
    deg_px = km_px / 111.0
    print(name, 'frame km', round(S), 'tex', TEX_W, TEX_H, 'km/px', round(km_px, 3), 'bounds', [round(b, 2) for b in bounds], flush=True)

    # vectors on the grid
    region = P.geom(box(*bounds).buffer(0.5)) if False else None
    bb = box(bounds[0] - 1, bounds[1] - 1, bounds[2] + 1, bounds[3] + 1)
    land_geoms, neighbour_lines = [], []
    for nm, g in countries().items():
        gg = wrapped(g, bb)
        if gg is None: continue
        pg = P.geom(gg)
        land_geoms.append(pg)
        if nm != name:
            neighbour_lines += lines_px(pg, xform)
    for _, g in geojson_geoms(f'{GEO}/ne_10m_minor_islands.geojson'):
        gg = wrapped(g, bb)
        if gg is not None: land_geoms.append(P.geom(gg))
    land = raster_polys(land_geoms, xform, (TEX_W, TEX_H))
    lakes = []
    for props, g in geojson_geoms(f'{GEO}/ne_10m_lakes.geojson'):
        gg = wrapped(g, bb)
        if gg is not None:
            lakes.append(P.geom(gg))
    lake = raster_polys(lakes, xform, (TEX_W, TEX_H)) if lakes else np.zeros_like(land)
    sel_mask = raster_polys([selp], xform, (TEX_W, TEX_H))

    # elevation
    elev_s, tz = terrarium(bounds, deg_px)
    H = elev_s(LON, LAT).astype(np.float32)
    # surface colour and land cover
    rgb_s, nrgb = esa_mosaic('rgb', bounds, deg_px)
    RGB, have_rgb = rgb_s(LON, LAT)
    map_s, nmap = esa_mosaic('map', bounds, deg_px)
    LC, have_lc = map_s(LON, LAT, order=0)
    LC = LC[0].astype(np.uint8)
    print(' tiles: terrarium z', tz, 'rgb', nrgb, 'landcover', nmap, flush=True)

    # land mask: mapped coastline, plus reclaimed land seen by ESA WorldCover 2021 when attached to mapped land
    landb = land > 0.5
    observed = have_lc & (LC != 80) & (LC != 0)
    near = ndimage.distance_transform_edt(~landb) * km_px < 5.0
    extra = observed & near & ~landb
    lab, nl = ndimage.label(extra | landb)
    keep_lab = np.unique(lab[landb]); keep_lab = keep_lab[keep_lab > 0]
    reclaimed = extra & np.isin(lab, keep_lab)
    landf = np.maximum(land, reclaimed.astype(np.float32))
    lakef = np.minimum(lake, landf)
    waterf = np.clip(1 - landf + lakef, 0, 1)
    reclaimed_km2 = float(reclaimed.sum() * km_px ** 2)

    # ---- height field (km, before exaggeration)
    hkm = np.maximum(H, 0) / 1000.0
    h99 = float(np.percentile(hkm[sel_mask > 0.5], 99.5)) if (sel_mask > 0.5).any() else 1.0
    # vertical exaggeration: grows with frame size, capped so the highest ranges stay under ~4.5% of the frame
    E = float(np.clip(min(0.7 * math.sqrt(S), 0.045 * S / max(h99, 0.05)), 2.0, 40.0))
    # flatten lakes at their surface level
    if lakes:
        lab_l, nlk = ndimage.label(lake > 0.5)
        if nlk:
            lvl = ndimage.percentile(hkm, lab_l, index=np.arange(1, nlk + 1), percentile=60) if hasattr(ndimage, 'percentile') else ndimage.median(hkm, lab_l, np.arange(1, nlk + 1))
            lvl = np.concatenate([[0], np.asarray(lvl)])
            hkm = np.where(lab_l > 0, lvl[lab_l], hkm)
    # some fine Terrarium tiles carry no bathymetry; take sea depth from a coarse zoom as well
    coarse_s, _ = terrarium(bounds, deg_px, zmax=5)
    Hc = coarse_s(LON, LAT).astype(np.float32)
    depth = np.maximum(np.maximum(-H, 0), np.maximum(-Hc, 0))

    # ---- colours (sRGB 0..1)
    rgb = np.clip(RGB.transpose(1, 2, 0) / 10000.0, 0, 1)
    # tone map Sentinel reflectance to a natural, slightly warm model-paint look
    rgb = np.clip(rgb * 3.4, 0, None)
    rgb = rgb / (1 + rgb * 0.55)
    rgb = rgb ** (1 / 1.25)
    lum = rgb.mean(axis=2, keepdims=True)
    rgb = np.clip(lum + (rgb - lum) * 1.25, 0, 1)
    rgb[..., 0] *= 1.04; rgb[..., 2] *= 0.94
    # fallback colours by land cover where no Sentinel data
    LCCOL = {10: (0.20, 0.32, 0.15), 20: (0.55, 0.50, 0.33), 30: (0.62, 0.60, 0.38), 40: (0.66, 0.62, 0.40),
             50: (0.62, 0.58, 0.55), 60: (0.78, 0.68, 0.52), 70: (0.95, 0.96, 0.98), 80: (0.2, 0.3, 0.35),
             90: (0.35, 0.42, 0.30), 95: (0.25, 0.35, 0.22), 100: (0.6, 0.6, 0.5), 0: (0.66, 0.60, 0.45)}
    fb = np.zeros_like(rgb)
    for k, v in LCCOL.items(): fb[LC == k] = v
    snowy = (hkm > 3.8 + 0.0 * LAT) | (np.abs(LAT) > 72)
    fb[(~have_lc) & snowy] = (0.93, 0.94, 0.96)
    fb[(~have_lc) & ~snowy] = (0.66, 0.60, 0.45)
    rgb = np.where(have_rgb[..., None] & (RGB.sum(0)[..., None] > 0), rgb, fb)
    # water colour from depth: shallow shelf to deep ocean
    t = np.clip(np.log1p(depth / 4.0) / np.log1p(2500 / 4.0), 0, 1)[..., None]
    shallow = np.array([0.22, 0.52, 0.52]); mid = np.array([0.07, 0.27, 0.36]); deep = np.array([0.03, 0.12, 0.22])
    wcol = np.where(t < 0.45, shallow + (mid - shallow) * (t / 0.45), mid + (deep - mid) * ((t - 0.45) / 0.55))
    coast_d = ndimage.distance_transform_edt(waterf > 0.5) * km_px
    surf = np.clip(1 - coast_d / max(km_px * 1.6, S * 0.0012), 0, 1)[..., None] * 0.55
    wcol = wcol * (1 - surf) + np.array([0.78, 0.86, 0.84]) * surf
    lakecol = np.array([0.08, 0.24, 0.27])
    wcol = np.where((lakef > 0.5)[..., None], lakecol, wcol)
    # neighbours a touch muted so the selected country reads first
    selb = ndimage.gaussian_filter(sel_mask, 1.0)
    lumn = rgb.mean(axis=2, keepdims=True)
    muted = lumn + (rgb - lumn) * 0.7
    muted = muted * 0.86 + 0.03
    landcol = rgb * selb[..., None] + muted * (1 - selb[..., None])
    col = landcol * (1 - waterf[..., None]) + wcol * waterf[..., None]

    # ---- paint borders into the colour texture (guaranteed visibility on every slope)
    colimg = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    ss = 2
    big = colimg.resize((TEX_W * ss, TEX_H * ss), Image.BICUBIC)
    dr = ImageDraw.Draw(big)
    lw = max(2, int(round(S * 0.0012 / km_px * ss)))
    for line in neighbour_lines:
        dr.line([(x * ss, y * ss) for x, y in line], fill=(40, 40, 40), width=max(1, lw // 3))
    sel_lines = lines_px(selp, xform)
    for line in sel_lines:
        dr.line([(x * ss, y * ss) for x, y in line], fill=(20, 18, 16), width=lw * 3, joint='curve')
    for line in sel_lines:
        dr.line([(x * ss, y * ss) for x, y in line], fill=(255, 246, 222), width=lw, joint='curve')
    colimg = big.resize((TEX_W, TEX_H), Image.LANCZOS)
    colimg.save(f'{outdir}/color.png')

    # water mask and land-cover helper rasters
    Image.fromarray((waterf * 255).astype(np.uint8)).save(f'{outdir}/water.png')
    # scene height raster (km * E) for the mesh, smoothed to grid scale
    np.save(f'{outdir}/height_km.npy', hkm.astype(np.float32))
    np.save(f'{outdir}/water.npy', waterf.astype(np.float32))
    ocean = np.clip(1 - landf, 0, 1)
    np.save(f'{outdir}/ocean.npy', ocean.astype(np.float32))
    hz = hkm * (1 - ocean)
    hmax = float(max(hz.max(), 1e-3))
    Image.fromarray((hz / hmax * 65535).astype(np.uint16)).save(f'{outdir}/height16.png')

    # ---- scatter: trees and buildings
    rng = np.random.default_rng(7)
    def pick(mask, n):
        ys_, xs_ = np.nonzero(mask)
        if len(xs_) == 0: return np.zeros((0, 2))
        idx = rng.choice(len(xs_), size=min(n, len(xs_)), replace=len(xs_) < n)
        return np.stack([xs_[idx] + rng.random(len(idx)), ys_[idx] + rng.random(len(idx))], 1)
    # only inside the visible footprint
    fpoly = Polygon([(x, y) for x, y, _ in foot[[0, 1, 3, 2]]])
    vis = raster_polys([fpoly], xform, (TEX_W, TEX_H), ss=1) > 0.5
    dry = (waterf < 0.05) & vis
    # tree size: about 0.22% of frame width on the ground
    tree_r = S * 0.0013
    area_px = tree_r ** 2 * math.pi / km_px ** 2
    forest = dry & (LC == 10)
    n_forest = int(min(220000, forest.sum() / max(area_px, 1e-6) * 0.7))
    shrub = dry & np.isin(LC, [20, 90, 95])
    n_shrub = int(min(12000, shrub.sum() / max(area_px, 1e-6) * 0.008))
    grass = dry & (LC == 30)
    n_grass = int(min(4000, grass.sum() / max(area_px, 1e-6) * 0.002))
    tp = np.concatenate([pick(forest, n_forest), pick(shrub, n_shrub), pick(grass, n_grass)])
    urban = dry & (LC == 50)
    bld_r = S * 0.0011
    n_urb = int(min(60000, urban.sum() / max(bld_r ** 2 / km_px ** 2, 1e-6) * 0.45))
    bp = pick(urban, n_urb)
    def to_scene(p):
        x = gx0 + p[:, 0] * km_px; y = gy1 - p[:, 1] * km_px
        return np.stack([x, y], 1)
    def sample_col(p):
        ix = np.clip(p[:, 0].astype(int), 0, TEX_W - 1); iy = np.clip(p[:, 1].astype(int), 0, TEX_H - 1)
        return col[iy, ix]
    tcol = sample_col(tp) if len(tp) else np.zeros((0, 3))
    conifer = np.zeros(len(tp), bool)
    if len(tp):
        ix = np.clip(tp[:, 0].astype(int), 0, TEX_W - 1); iy = np.clip(tp[:, 1].astype(int), 0, TEX_H - 1)
        conifer = (np.abs(LAT[iy, ix]) > 50) | (hkm[iy, ix] > 1.8)
    np.savez_compressed(f'{outdir}/scatter.npz', trees=to_scene(tp) if len(tp) else np.zeros((0, 2)), tree_col=tcol,
                        conifer=conifer, buildings=to_scene(bp) if len(bp) else np.zeros((0, 2)),
                        bld_col=sample_col(bp) if len(bp) else np.zeros((0, 3)))

    # ---- border polylines in scene coordinates (km)
    def ring_list(g, seg):
        out = []
        for p in polys(g):
            r = p.exterior.segmentize(seg)
            out.append([list(c) for c in r.coords])
        return out
    border = ring_list(selp, km_px * 2)

    # ---- infrastructure
    u = S * MODEL_UNIT   # model unit: 15% of frame width, same rule in every country
    def land_at(x, y):
        ix = int((x - gx0) / km_px); iy = int((gy1 - y) / km_px)
        if 0 <= ix < TEX_W and 0 <= iy < TEX_H: return waterf[iy, ix] < 0.5
        return False
    def frac_land(cx, cy, hw, hh, ang):
        ca, sa = math.cos(ang), math.sin(ang); n = 0; k = 0
        for a in np.linspace(-hw, hw, 9):
            for b in np.linspace(-hh, hh, 5):
                x = cx + a * ca - b * sa; y = cy + a * sa + b * ca
                k += 1; n += land_at(x, y)
        return n / k
    gyH = np.gradient(ndimage.gaussian_filter(hkm, 3))
    models, report_only, placed = [], [], []
    order = sorted(assets, key=lambda a: priority(model_kind(a)[0]))
    # how far each model and its highlight ring reach from its centre, in model units
    REACH = {'airport': 0.67, 'port': 0.6, 'rail': 0.62, 'road': 0.62, 'metro': 0.42, 'tunnel': 0.37, 'dam': 0.37,
             'datacenter': 0.42, 'towers': 0.45, 'refinery': 0.47, 'nuclear': 0.42, 'lng': 0.47, 'plant': 0.42, 'bridge': 0.44}
    def footprint(m):
        # a model as a segment plus a radius: line models along their route, the rest as a disc
        k, u_ = m['kind'], m['u']
        if k in ('rail', 'road', 'metro', 'tunnel'):
            L = (1.0 if k in ('rail', 'road') else 0.6 if k == 'metro' else 0.5) * u_ * m.get('len_frac', 1.0)
            dx, dy = math.cos(m['rot']) * L / 2, math.sin(m['rot']) * L / 2
            return (m['x'] - dx, m['y'] - dy, m['x'] + dx, m['y'] + dy, 0.18 * u_)
        return (m['x'], m['y'], m['x'], m['y'], REACH.get(k, 0.5) * u_)
    def seg_dist(f, g):
        # gap between two footprints (negative when they overlap, with a 5% margin)
        def pt_seg(px, py, ax, ay, bx, by):
            vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy
            t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
            return math.hypot(px - ax - t * vx, py - ay - t * vy)
        d = min(pt_seg(f[0], f[1], *g[:4]), pt_seg(f[2], f[3], *g[:4]), pt_seg(g[0], g[1], *f[:4]), pt_seg(g[2], g[3], *f[:4]))
        return d - (f[4] + g[4]) * 1.05
    KIND_SCALE = {'port': 0.72, 'airport': 0.85}
    def try_place(a, kind, u, max_len=1.0):
        u = u * KIND_SCALE.get(kind, 1.0)
        x, y = P.xy(a['lon'], a['lat'])
        m = {'id': a['id'], 'name': a['name'], 'kind': kind, 'x': x, 'y': y, 'rot': 0.0, 'notes': []}
        b = BEARINGS.get(a['id'])
        if b and 'a' in b:
            b = dict(b, deg=bearing(*b['a'], *b['b']))
        if b:
            if 'portal' in b:
                px, py = P.xy(*b['portal']); m['x'], m['y'] = px, py; x, y = px, py
                m['portal_xy'] = [px, py]
                m['notes'].append('portal: ' + b.get('portal_src', ''))
            # convert geographic bearing to scene angle (x east, y north), counter-clockwise from +x
            bx, by = P.xy(a['lon'] + math.sin(math.radians(b['deg'])) * 0.1, a['lat'] + math.cos(math.radians(b['deg'])) * 0.1)
            ax, ay = P.xy(a['lon'], a['lat'])
            m['rot'] = math.atan2(by - ay, bx - ax)
            m['notes'].append('bearing from ' + b.get('from', ''))
        # avoid overlapping models: a lower priority record that collides is tried smaller, then left to the report
        if kind == 'tunnel' and 'portal' not in (b or {}):
            return None, 'Buried tunnel with no verified portal in this pass'
        if kind in ('airport', 'datacenter', 'towers', 'refinery', 'nuclear', 'lng', 'plant', 'rail', 'metro', 'road', 'tunnel', 'dam'):
            # land footprint check; nudge inland up to 1u if needed
            need = {'airport': (0.55, 0.32), 'datacenter': (0.3, 0.2), 'towers': (0.3, 0.3), 'refinery': (0.35, 0.25),
                    'nuclear': (0.3, 0.2), 'lng': (0.35, 0.25), 'plant': (0.3, 0.2), 'rail': (0.8, 0.05),
                    'metro': (0.6, 0.05), 'road': (0.8, 0.05), 'tunnel': (0.3, 0.05), 'dam': (0.25, 0.1)}[kind]
            # coastal plants and new cities may meet the shore; airports and inland sites must sit fully on land
            min_land, max_move = {'airport': (0.97, 0.25), 'datacenter': (0.97, 0.25), 'towers': (0.6, 0.3),
                                  'lng': (0.75, 0.3), 'nuclear': (0.75, 0.3), 'refinery': (0.75, 0.3),
                                  'plant': (0.75, 0.3)}.get(kind, (0.0, 0.0))
            best = (frac_land(x, y, need[0] * u, need[1] * u, m['rot']), x, y)
            if best[0] < min_land and kind not in ('rail', 'metro', 'road', 'tunnel', 'dam'):
                found = None
                for r in np.linspace(0.025, max_move, 12) * min(u, S * 0.055):  # nudge distance stays as before
                    for th in np.linspace(0, 2 * math.pi, 36, endpoint=False):
                        cx, cy = x + r * math.cos(th), y + r * math.sin(th)
                        f = frac_land(cx, cy, need[0] * u, need[1] * u, m['rot'])
                        if f >= min_land and (found is None or f > found[0]): found = (f, cx, cy)
                    if found: break
                if found: best = found
                moved = math.hypot(best[1] - x, best[2] - y)
                if best[0] < min_land:
                    return None, 'The model would not fit on mapped land near the site at country scale; details in the report'
                if (best[1], best[2]) != (x, y):
                    m['notes'].append(f'moved {math.hypot(best[1]-x, best[2]-y):.1f} km inland to keep the footprint on mapped land')
                m['x'], m['y'] = best[1], best[2]
            m['land_fraction'] = round(best[0], 3)
        if kind in ('port', 'lng', 'nuclear', 'refinery', 'towers', 'bridge'):
            # seaward direction from the water around the site
            ix = int((m['x'] - gx0) / km_px); iy = int((gy1 - m['y']) / km_px)
            R = int(max(3, u * 0.9 / km_px))
            win = waterf[max(0, iy - R):iy + R + 1, max(0, ix - R):ix + R + 1]
            yy, xx = np.mgrid[max(0, iy - R):max(0, iy - R) + win.shape[0], max(0, ix - R):max(0, ix - R) + win.shape[1]]
            wsum = (win > 0.5).sum()
            if wsum:
                dx = ((xx - ix) * (win > 0.5)).sum() / wsum; dy = -((yy - iy) * (win > 0.5)).sum() / wsum
                m['sea'] = math.atan2(dy, dx)
                m['water_share'] = round(float((win > 0.5).mean()), 3)
            if kind == 'port' and wsum:
                # put the quay on the mapped shore: nearest land pixel next to water along the seaward line
                best = None
                for r in np.linspace(-0.8, 0.8, 33) * u:
                    cx, cy = m['x'] + r * math.cos(m['sea']), m['y'] + r * math.sin(m['sea'])
                    if land_at(cx, cy) and not land_at(cx + 0.12 * u * math.cos(m['sea']), cy + 0.12 * u * math.sin(m['sea'])):
                        if best is None or abs(r) < abs(best[0]): best = (r, cx, cy)
                if best:
                    if abs(best[0]) > 0.01: m['notes'].append(f'quay set on the mapped shore {abs(best[0]):.1f} km from the record point')
                    m['x'], m['y'] = best[1], best[2]
                # ship must sit on water
                sx = m['x'] + 0.45 * u * math.cos(m['sea']); sy = m['y'] + 0.45 * u * math.sin(m['sea'])
                m['ship_on_water'] = bool(frac_land(sx, sy, 0.22 * u, 0.05 * u, m['sea'] + math.pi / 2) < 0.01)
        if kind == 'dam':
            ix = int((m['x'] - gx0) / km_px); iy = int((gy1 - m['y']) / km_px)
            gy_, gx_ = gyH[0][iy, ix], gyH[1][iy, ix]
            m['rot'] = math.atan2(gy_, -gx_) if abs(gx_) + abs(gy_) > 0 else 0.0  # wall across the slope
        if kind in ('rail', 'metro', 'road', 'tunnel'):
            L = (1.0 if kind in ('rail', 'road') else 0.6 if kind == 'metro' else 0.5) * u
            ca, sa = math.cos(m['rot']), math.sin(m['rot'])
            def line_land(cx, cy, L):
                return np.mean([land_at(cx + t * ca, cy + t * sa) for t in np.linspace(-L / 2, L / 2, 41)])
            best = None
            for frac, lim in ((1.0, 0.6), (0.75, 0.6), (0.5, 0.6), (1.0, 1.5), (0.5, 1.5), (0.35, 1.5)):
                if frac > max_len: continue
                for _once in (0,):
                    for off in np.linspace(-lim, lim, 25) * u:
                        cx, cy = x + off * ca, y + off * sa
                        f = line_land(cx, cy, L * frac)
                        if f > 0.999 and (best is None or abs(off) < abs(best[0])): best = (off, cx, cy, frac)
                    if best: break
                if best: break
            if not best:
                return None, 'No section of the route fits on mapped land at this scale'
            m['x'], m['y'], m['len_frac'] = best[1], best[2], best[3]
            if abs(best[0]) > 1e-6: m['notes'].append(f'section centred {abs(best[0]):.0f} km along the route from the record point to stay on land')
            m['land_fraction'] = 1.0
        if kind == 'port' and not m.get('ship_on_water'):
            for dist_ in np.linspace(0.3, 0.9, 13) * u:
                for dth in (0, 0.3, -0.3, 0.6, -0.6):
                    th = m['sea'] + dth
                    sx = m['x'] + dist_ * math.cos(th); sy = m['y'] + dist_ * math.sin(th)
                    if frac_land(sx, sy, 0.27 * u, 0.05 * u, m['sea'] - math.pi / 2) == 0:
                        m['ship'] = [sx, sy]; m['ship_on_water'] = True; break
                if m.get('ship_on_water'): break
        elif kind == 'port':
            m['ship'] = [m['x'] + 0.45 * u * math.cos(m['sea']), m['y'] + 0.45 * u * math.sin(m['sea'])]
        m['u'] = u
        if any(seg_dist(footprint(m), q) < 0 for q in placed):
            return None, 'Too close to another modelled project at country scale; details in the report'
        return m, None

    STEPS = (1.0, 0.85, 0.75, 0.65, 0.55, 0.45)
    LINES = ('rail', 'road', 'metro', 'tunnel')
    by_id = {a['id']: a for a in assets}
    def fit_any(a, kind):
        for f in STEPS:
            for ml in ((1.0, 0.75, 0.5) if kind in LINES else (1.0,)):
                m, _ = try_place(a, kind, u * f, ml)
                if m: return m
        return None
    def make_room(a, kind):
        for j in reversed(range(len(models))):
            q = models[j]
            if q['kind'] in ('port', 'airport'): continue
            saved = placed.pop(j)
            for f in STEPS:
                for ml in ((1.0, 0.75, 0.5) if q['kind'] in LINES else (1.0,)):
                    if u * f > q['u'] * 1.001 or (u * f >= q['u'] * 0.999 and ml >= q.get('len_frac', 1.0)): continue
                    q2, _ = try_place(by_id[q['id']], q['kind'], u * f, ml)
                    if not q2: continue
                    placed.insert(j, footprint(q2))
                    m = fit_any(a, kind)
                    if m:
                        models[j] = q2; return m
                    placed.pop(j)
            placed.insert(j, saved)
        return None
    for a in order:
        kind, why = model_kind(a)
        if not kind:
            report_only.append({'id': a['id'], 'name': a['name'], 'why': why}); continue
        if not sel.buffer(0.35).contains(Point(a['lon'], a['lat'])):
            report_only.append({'id': a['id'], 'name': a['name'], 'why': 'Record coordinate falls outside the mapped country; not depicted until the coordinate is checked'}); continue
        # one size rule: full model unit, stepping down (to about the earlier 7.5% size at most) only where neighbours or the coast leave no room
        m = None
        for f in STEPS:
            for ml in ((1.0, 0.75, 0.5) if kind in ('rail', 'road', 'metro', 'tunnel') else (1.0,)):
                m, why_not = try_place(a, kind, u * f, ml)  # a line model may show a shorter section first
                if m: break
            if m: break
        if not m and why_not.startswith('Too close'):
            # make room by drawing an earlier model smaller (or a line as a shorter section), rather than drop this one
            m = make_room(a, kind)
        if not m:
            report_only.append({'id': a['id'], 'name': a['name'], 'why': why_not}); continue
        placed.append(footprint(m))
        models.append(m)

    # ---- mapped context infrastructure (Natural Earth roads, railways, ports, airports), smaller and without rings
    cities = city_clusters(P, sel, S, placed, seg_dist)
    context_lines, context_models = context_infra(P, sel, S, u, try_place, footprint, placed, seg_dist)

    scene = dict(hmax=hmax, name=name, lon0=lon0, lat0=lat0, elev_deg=ELEV_DEG, hfov=HFOV, w=W_PX, h=H_PX,
                 target=T.tolist(), cam=C.tolist(), dist=dist, frame_km=S, exag=E, km_px=km_px,
                 grid=[gx0, gy0, gx1, gy1], tex=[TEX_W, TEX_H], unit=u, tree_r=tree_r, bld_r=bld_r,
                 border=border, models=models, report_only=report_only,
                 context_lines=context_lines, context_models=context_models, cities=cities,
                 dropped_parts=[{'lon': round(p.representative_point().x, 2), 'lat': round(p.representative_point().y, 2),
                                 'km2': round(P.geom(p).area)} for p in dropped],
                 reclaimed_km2=round(reclaimed_km2, 1),
                 n_trees=int(len(tp)), n_buildings=int(len(bp)))
    json.dump(scene, open(f'{outdir}/scene.json', 'w'))
    print(' models', [(m['kind'], m['name']) for m in models], 'report-only', len(report_only), 'dropped parts', len(dropped), flush=True)

def city_clusters(P, sel, S, placed, seg_dist):
    """The largest cities (Natural Earth populated places) as miniature skylines, kept clear of project models."""
    feats = json.load(open(f'{GEO}/ne_10m_populated_places_simple.geojson'))['features']
    cand = []
    for f in feats:
        p = f['properties']
        lon, lat = f['geometry']['coordinates'][:2]
        if not sel.contains(Point(lon, lat)): continue
        cand.append((p.get('pop_max') or 0, p.get('name'), lon, lat))
    cand.sort(reverse=True)
    out = []
    for pop, nm, lon, lat in cand[:8]:
        if len(out) >= 3 or pop < 300000: break
        x, y = P.xy(lon, lat)
        r = S * float(np.clip(0.03 * (pop / 1e7) ** 0.3, 0.016, 0.04))
        disc = (x, y, x, y, r)
        if any(seg_dist(disc, q) < 0 for q in placed): continue
        placed.append(disc)
        out.append({'name': nm, 'x': x, 'y': y, 'r': r, 'pop': int(pop)})
    return out

CTX_UNIT = 0.45   # context models are 45% of a tracked model's size

def context_infra(P, sel, S, u, try_place, footprint, placed, seg_dist):
    """Real roads, railways, ports and airports from Natural Earth 1:10m inside the selected country."""
    from shapely.geometry import shape
    tol = S * 0.0015
    area = sel.buffer(0)
    lines = []
    for path, kind, ok, budget in (
            (f'{GEO}/ne_10m_railroads.geojson', 'rail', lambda p: (p.get('scalerank') or 99) <= 8, 2.0),
            (f'{GEO}/ne_10m_roads.geojson', 'road',
             lambda p: p.get('type') in ('Major Highway', 'Beltway') or p.get('expressway') == 1, 2.5)):
        cand = []
        for f in json.load(open(path))['features']:
            p = f['properties']
            if not ok(p) or not f.get('geometry'): continue
            g = shape(f['geometry'])
            if not g.intersects(area): continue
            g = g.intersection(area)
            if g.is_empty: continue
            pg = P.geom(g)
            parts = getattr(pg, 'geoms', [pg])
            for q in parts:
                if q.geom_type == 'LineString' and q.length > 0:
                    cand.append(((p.get('scalerank') or 99), q))
        cand.sort(key=lambda c: c[0])
        # most important ranks first; within the rank that crosses the budget, keep only its longest connected routes
        from shapely.ops import linemerge
        total, keep = 0.0, []
        for r in sorted(set(c[0] for c in cand)):
            grp = unary_union([q for rank, q in cand if rank == r])
            grp = linemerge(grp) if grp.geom_type == 'MultiLineString' else grp
            pieces = sorted([q for q in getattr(grp, 'geoms', [grp]) if q.geom_type == 'LineString' and q.length > S * 0.03],
                            key=lambda q: -q.length)
            full = total + sum(q.length for q in pieces) <= budget * S
            for q in pieces:
                if not full and total + q.length > budget * S: continue
                total += q.length; keep.append(q)
            if not full: break
        if keep:
            merged = unary_union(keep)
            merged = linemerge(merged) if merged.geom_type == 'MultiLineString' else merged
            for q in getattr(merged, 'geoms', [merged]):
                if q.geom_type == 'LineString' and q.length > S * 0.004:
                    lines.append({'kind': kind, 'xy': [[round(x, 2), round(y, 2)] for x, y in q.simplify(tol).coords]})
    models = []
    for path, kind, ok, cap in ((f'{GEO}/ne_10m_ports.geojson', 'port', lambda p: True, 4),
                                (f'{GEO}/ne_10m_airports.geojson', 'airport', lambda p: 'major' in (p.get('type') or ''), 4)):
        feats = [f for f in json.load(open(path))['features'] if ok(f['properties'])]
        feats.sort(key=lambda f: f['properties'].get('scalerank') or 99)
        n = 0
        for f in feats:
            if n >= cap: break
            lon, lat = f['geometry']['coordinates'][:2]
            if not area.buffer(0.05).contains(Point(lon, lat)): continue
            a = {'id': f'ctx-{kind}-{n}-{lon:.2f}', 'name': f['properties'].get('name') or kind, 'lon': lon, 'lat': lat}
            m, why = try_place(a, kind, u * CTX_UNIT)
            if not m: continue
            if kind == 'port' and (not m.get('ship_on_water') or m.get('water_share', 0) > 0.7): continue  # no big port on a small island
            m['context'] = True
            placed.append(footprint(m)); models.append(m); n += 1
    return lines, models

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
