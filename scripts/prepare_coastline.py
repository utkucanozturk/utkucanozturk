"""One-off: clip and simplify Natural Earth 1:50m land (public domain) to the header's extent.
Writes scripts/land_lonlat.json, which build_header.py reads (so the build needs only the standard library).
Run: pip install shapely && python3 scripts/prepare_coastline.py
Source: https://github.com/nvkelso/natural-earth-vector (geojson/ne_50m_land.geojson)."""
import json, urllib.request
from pathlib import Path
from shapely.geometry import shape, box, mapping

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson"
BBOX = box(-50, 26, 42, 62)
data = json.load(urllib.request.urlopen(URL))
rings = []
for f in data["features"]:
    g = shape(f["geometry"]).intersection(BBOX)
    if g.is_empty:
        continue
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 0.25:
            continue
        p = p.simplify(0.07, preserve_topology=True)
        rings.append([[round(x, 2), round(y, 2)] for x, y in p.exterior.coords])
out = Path(__file__).with_name("land_lonlat.json")
out.write_text(json.dumps(rings, separators=(",", ":")))
print(len(rings), "rings,", sum(map(len, rings)), "points ->", out)
