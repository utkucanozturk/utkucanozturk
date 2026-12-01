"""Draw the profile header (a network map card) and the link buttons into readme-assets/.
Run: python3 scripts/build_header.py  (standard library only; land shapes come from
scripts/land_lonlat.json, made once by scripts/prepare_coastline.py from Natural Earth).
SVGs shown through <img> cannot fetch web fonts or images, so text uses system font stacks
and everything is drawn inline. Light and dark variants are picked in the README with <picture>."""
import json, math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "readme-assets"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', 'DejaVu Sans Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, 'DejaVu Sans', sans-serif"

THEMES = {
    "dark": dict(sea="#0b1220", land="#141c28", coast="#2a3a52", grat="#16213a", hex="#3fb950",
                 panel="#0d1117", border="#30363d", name="#f0f6fc", text="#c9d1d9", muted="#8b949e",
                 accent="#79c0ff", route="#58a6ff", node="#e6edf3", here="#3fb950", key="#e3b341",
                 chip_bg="#12261a", chip_fg="#3fb950", halo="#0b1220"),
    "light": dict(sea="#eaf2fb", land="#ffffff", coast="#c3d1e0", grat="#d9e4f0", hex="#1a7f37",
                  panel="#ffffff", border="#d0d7de", name="#1f2328", text="#24292f", muted="#59636e",
                  accent="#0969da", route="#0969da", node="#ffffff", here="#1a7f37", key="#9a6700",
                  chip_bg="#dafbe1", chip_fg="#1a7f37", halo="#eaf2fb"),
}

NAME = "Utku Can"
TAGLINE = "Geospatial AI · Connectivity · Open Source"
ROLE = ["AI Researcher / Data Scientist", "UNICEF Digital Inclusion & Giga"]
LAYERS = [  # value lines wrap at ~40 monospace chars
    ("focus", ["geospatial ML · graph algorithms", "· geospatial agent tools"]),
    ("domain", ["connectivity · telecom · infrastructure", "· climate · network telemetry"]),
    ("stack", ["PyTorch · GeoPandas · PostGIS", "· Earth Engine · LLM agents"]),
    ("oss", ["giga-spatial · 35+ releases", "· open-source lead"]),
    ("training", ["BSc IE, METU", "· MSc Data Science coursework, LMU"]),
]
# path in order; label offset (dx, dy) and anchor chosen so nothing collides
CITIES = [
    ("Izmir", 38.42, 27.14, (0, 20), "middle"),
    ("Ankara", 39.93, 32.86, (0, -12), "middle"),
    ("Istanbul", 41.01, 28.98, (0, -12), "middle"),
    ("Coimbra", 40.21, -8.43, (-12, 4), "end"),
    ("Munich", 48.14, 11.58, (8, 18), "start"),
    ("Berlin", 52.52, 13.40, (10, 4), "start"),
    ("Barcelona", 41.39, 2.17, (36, 5), "start"),
]
# how each leg is routed: waypoints (lat, lon) between nodes, and "hv" (straight run, then 45 degree run)
# or "dv" (45 degree run first). Istanbul to Coimbra runs as a sea cable through the Mediterranean.
LEGS = [
    ([], "hv"),                                            # Izmir -> Ankara
    ([], "hv"),                                            # Ankara -> Istanbul
    ([(36.6, 22.8), (37.4, 11.2), (36.0, -5.6)], "hv"),    # Istanbul -> Coimbra
    ([], "dv"),                                            # Coimbra -> Munich
    ([], "hv"),                                            # Munich -> Berlin
    ([], "dv"),                                            # Berlin -> Barcelona
]
HERE = "Barcelona"

W, H, FOOT = 1000, 460, 40
LAT0 = 45.0
K = math.cos(math.radians(LAT0))
SCALE = 15.0           # px per degree of latitude (equirectangular, true scale at 45 N)
X0, LON0 = 504, -10.0  # x of lon -10
Y0, LATTOP = 56, 54.0  # y of lat 54

def P(lat, lon):
    x = X0 + (lon - LON0) * K * SCALE  # lon scaled by cos(45 N)
    y = Y0 + (LATTOP - lat) * SCALE
    return x, y

def t(x, y, s, fill, size, font=MONO, weight="400", anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{escape(font, {chr(39): "&apos;"})}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')

def octilinear(a, b, mode):
    """Corner point joining a to b with one straight (horizontal or vertical) run and one 45 degree run."""
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    d = min(abs(dx), abs(dy))
    if mode == "hv":  # straight first
        return (x2 - math.copysign(d, dx), y1) if abs(dx) > abs(dy) else (x1, y2 - math.copysign(d, dy))
    return (x1 + math.copysign(d, dx), y1 + math.copysign(d, dy))  # diagonal first

def route_path(r=12):
    """Octilinear route through the nodes in path order with rounded bends, like a planned cable."""
    nodes = [P(lat, lon) for _, lat, lon, _, _ in CITIES]
    stops = [nodes[0]]
    for i, (via, mode) in enumerate(LEGS):
        for p in [P(*v) for v in via] + [nodes[i + 1]]:
            mid = octilinear(stops[-1], p, mode)
            if math.dist(mid, stops[-1]) > 1 and math.dist(mid, p) > 1:
                stops.append(mid)
            stops.append(p)
    d = [f"M{stops[0][0]:.1f} {stops[0][1]:.1f}"]
    for a, b, c in zip(stops, stops[1:], stops[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        rr = min(r, la / 2, lc / 2)
        p1 = (b[0] + (a[0] - b[0]) * rr / la, b[1] + (a[1] - b[1]) * rr / la)
        p2 = (b[0] + (c[0] - b[0]) * rr / lc, b[1] + (c[1] - b[1]) * rr / lc)
        d.append(f"L{p1[0]:.1f} {p1[1]:.1f} Q{b[0]:.1f} {b[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    d.append(f"L{stops[-1][0]:.1f} {stops[-1][1]:.1f}")
    return " ".join(d), sum(math.dist(a, b) for a, b in zip(stops, stops[1:]))

def hexagon(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * i + 30)):.1f},{cy + r * math.sin(math.radians(60 * i + 30)):.1f}" for i in range(6))

def header(theme):
    c = THEMES[theme]
    mapH = H - FOOT
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Utku Can. Network map of his path, Izmir to Barcelona, beside a map legend with his focus, domain, stack, open source work and training.">',
         f'<title>Utku Can, AI Researcher / Data Scientist, UNICEF Digital Inclusion &amp; Giga</title>',
         '<defs><clipPath id="card"><rect x="0" y="0" width="1000" height="460" rx="14"/></clipPath>'
         f'<clipPath id="map"><rect x="0" y="0" width="{W}" height="{mapH}"/></clipPath></defs>',
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="{c["sea"]}"/>',
         '<g clip-path="url(#map)">']
    # graticule every 5 degrees
    for lon in range(-50, 45, 5):
        x, _ = P(0, lon)
        o.append(f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="{mapH}" stroke="{c["grat"]}" stroke-width="1"/>')
    for lat in range(30, 61, 5):
        _, y = P(lat, 0)
        o.append(f'<line x1="0" y1="{y:.1f}" x2="{W}" y2="{y:.1f}" stroke="{c["grat"]}" stroke-width="1"/>')
    # land
    for ring in json.loads((ROOT / "land_lonlat.json").read_text()):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (P(lat, lon) for lon, lat in ring))
        o.append(f'<polygon points="{pts}" fill="{c["land"]}" stroke="{c["coast"]}" stroke-width="1" stroke-linejoin="round"/>')
    # H3-style hex hint around the current node
    hx, hy = P(41.39, 2.17)
    r = 9
    for q in range(-2, 3):
        for s in range(-2, 3):
            if abs(q + s) > 2:
                continue
            cx = hx + r * math.sqrt(3) * (q + s / 2)
            cy = hy + r * 1.5 * s
            op = 0.22 - 0.06 * max(abs(q), abs(s), abs(q + s))
            o.append(f'<polygon points="{hexagon(cx, cy, r - 0.6)}" fill="{c["hex"]}" fill-opacity="{op:.2f}" stroke="{c["hex"]}" stroke-opacity="{op + 0.1:.2f}" stroke-width="0.8"/>')
    # route
    d, length = route_path()
    o.append(f'<path id="route" d="{d}" fill="none" stroke="{c["route"]}" stroke-opacity=".25" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{c["route"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    # travelling signal (SMIL; the static frame looks complete without it)
    o.append(f'<circle r="3.2" fill="{c["node"]}" stroke="{c["route"]}" stroke-width="1.5">'
             f'<animateMotion dur="{length / 70:.1f}s" repeatCount="indefinite" rotate="0"><mpath href="#route"/></animateMotion></circle>')
    # nodes and labels
    for i, (name, lat, lon, (dx, dy), anchor) in enumerate(CITIES):
        x, y = P(lat, lon)
        if name == HERE:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="none" stroke="{c["here"]}" stroke-width="1.5">'
                     '<animate attributeName="r" values="8;16;8" dur="2.4s" repeatCount="indefinite"/>'
                     '<animate attributeName="stroke-opacity" values=".9;0;.9" dur="2.4s" repeatCount="indefinite"/></circle>')
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{c["here"]}" stroke="{c["halo"]}" stroke-width="2"/>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{c["node"]}" stroke="{c["route"]}" stroke-width="2"/>')
        label = f"{i + 1} {name}"
        fill, weight = (c["here"], "700") if name == HERE else (c["text"], "600")
        halo = f' stroke="{c["halo"]}" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke"'
        o.append(t(x + dx, y + dy, label, fill, 12, SANS, weight, anchor, halo))
    o.append('</g>')
    # legend panel
    px, py, pw = 20, 20, 424
    ph = mapH - 2 * py
    o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{c["panel"]}" fill-opacity=".94" stroke="{c["border"]}"/>')
    x = px + 22
    o += [t(x, py + 52, NAME, c["name"], 34, SANS, "700"),
          t(x, py + 78, TAGLINE, c["accent"], 13, MONO, "600"),
          t(x, py + 108, ROLE[0], c["text"], 16, SANS, "600"),
          t(x, py + 130, ROLE[1], c["text"], 16, SANS, "600")]
    o.append(f'<line x1="{x}" y1="{py + 148}" x2="{px + pw - 22}" y2="{py + 148}" stroke="{c["border"]}"/>')
    o.append(t(x, py + 168, "LAYERS", c["muted"], 11, MONO, "700", extra=' letter-spacing="1.5"'))
    y = py + 190
    for key, vals in LAYERS:
        o.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="2.5" fill="{c["accent"]}"/>')
        o.append(f'<path d="M{x + 2.8} {y - 4.2} L{x + 5.2} {y - 1.6} L{x + 9.4} {y - 6.6}" fill="none" stroke="{c["panel"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
        o.append(t(x + 20, y, key, c["key"], 12, MONO, "700"))
        for k, v in enumerate(vals):
            o.append(t(x + 86, y + k * 16, v, c["text"], 12, MONO))
        y += 16 * len(vals) + 7
    # footer strip
    fy = mapH
    o.append(f'<rect x="0" y="{fy}" width="{W}" height="{FOOT}" fill="{c["panel"]}"/>')
    o.append(f'<line x1="0" y1="{fy}" x2="{W}" y2="{fy}" stroke="{c["border"]}"/>')
    cy = fy + FOOT / 2
    # scale bar: 500 km at 45 N
    bar = 500 / 111.32 * SCALE  # px for 500 km (one degree of latitude is 111.32 km)
    bx = 24
    o.append(f'<path d="M{bx} {cy - 4} V{cy + 3} H{bx + bar:.1f} V{cy - 4}" fill="none" stroke="{c["muted"]}" stroke-width="1.5"/>')
    o.append(f'<line x1="{bx + bar / 2:.1f}" y1="{cy}" x2="{bx + bar / 2:.1f}" y2="{cy + 3}" stroke="{c["muted"]}" stroke-width="1.5"/>')
    o.append(t(bx + bar + 10, cy + 4, "500 km", c["muted"], 11))
    # north arrow
    nx = 190
    o.append(f'<path d="M{nx} {cy - 9} L{nx + 5} {cy + 7} L{nx} {cy + 3} L{nx - 5} {cy + 7} Z" fill="{c["muted"]}"/>')
    o.append(t(nx + 11, cy + 4, "N", c["muted"], 11, MONO, "700"))
    o.append(t(240, cy + 4, "equirectangular · Natural Earth", c["muted"], 11))
    o.append(t(560, cy + 4, "41.39° N, 2.17° E · Barcelona", c["text"], 11, MONO, "600"))
    chip = "route: 7 nodes · connected"
    cw = len(chip) * 6.6 + 30
    cx0 = W - 20 - cw
    o.append(f'<rect x="{cx0:.1f}" y="{cy - 11}" width="{cw:.1f}" height="22" rx="11" fill="{c["chip_bg"]}" stroke="{c["chip_fg"]}" stroke-opacity=".5"/>')
    o.append(f'<circle cx="{cx0 + 13:.1f}" cy="{cy}" r="3.5" fill="{c["chip_fg"]}"/>')
    o.append(t(cx0 + 23, cy + 4, chip, c["chip_fg"], 11, MONO, "600"))
    o.append('</g>')
    o.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{c["border"]}"/>')
    o.append('</svg>')
    (OUT / f"header-{theme}.svg").write_text("\n".join(o) + "\n", encoding="utf-8")

# link buttons --------------------------------------------------------------
def icon_globe(x, y, col, bg):
    cx, cy = x + 8, y + 8
    return (f'<g fill="none" stroke="{col}" stroke-width="1.5"><circle cx="{cx}" cy="{cy}" r="7"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="3" ry="7"/><line x1="{x + 1}" y1="{cy}" x2="{x + 15}" y2="{cy}"/></g>')

def icon_box(label, size):
    def draw(x, y, col, bg):
        return (f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{col}"/>'
                + t(x + 8, y + 12, label, bg, size, SANS, "700", "middle"))
    return draw

def icon_branch(x, y, col, bg):
    return (f'<g fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round">'
            f'<circle cx="{x + 4}" cy="{y + 3}" r="2"/><circle cx="{x + 4}" cy="{y + 13}" r="2"/><circle cx="{x + 12}" cy="{y + 5}" r="2"/>'
            f'<line x1="{x + 4}" y1="{y + 5}" x2="{x + 4}" y2="{y + 11}"/><path d="M{x + 12} {y + 7} C{x + 12} {y + 10} {x + 4} {y + 9} {x + 4} {y + 11}"/></g>')

BUTTONS = [  # name, dark colour, light colour, icon
    ("website", "#3fb950", "#1a7f37", icon_globe),
    ("linkedin", "#4c8dff", "#0a66c2", icon_box("in", 10.5)),
    ("openreview", "#f0883e", "#bc4c00", icon_box("OR", 8)),
    ("github", "#bc8cff", "#8250df", icon_branch),
]

def button(name, col, icon, theme):
    c = THEMES[theme]
    cw = 8.4  # approx advance of a 14px monospace glyph
    w = round(34 + cw * (len(name) + 2) + 16)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 32" width="{w}" height="32" role="img" aria-label="{name}">',
         f'<title>{name}</title>',
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="31" rx="16" fill="{c["panel"]}"/>',
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="31" rx="16" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".6"/>',
         icon(12, 8, col, c["panel"]),
         t(35, 21, "--", c["muted"], 14, weight="500"),
         t(35 + 2 * cw, 21, name, col, 14, weight="500"),
         '</svg>']
    (OUT / f"{name}-{theme}.svg").write_text("\n".join(o) + "\n", encoding="utf-8")

if __name__ == "__main__":
    assert all(len(v) <= 40 for _, vs in LAYERS for v in vs), "wrap long layer values"
    OUT.mkdir(exist_ok=True)
    for th in THEMES:
        header(th)
        for n, dark, light, icon in BUTTONS:
            button(n, dark if th == "dark" else light, icon, th)
    print("wrote", len(list(OUT.glob("*.svg"))), "svgs")
