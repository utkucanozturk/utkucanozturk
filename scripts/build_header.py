"""Draw the profile header card and link buttons into readme-assets/.
Run: python3 scripts/build_header.py  (standard library only).
Technique follows github.com/chenyangsu/chenyangsu: plain static SVGs drawn by a script,
committed to the repo, shown via <picture> with light and dark variants.
SVGs shown through <img> cannot fetch web fonts, so text uses system font stacks."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "readme-assets"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', 'DejaVu Sans Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, 'DejaVu Sans', sans-serif"

THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", border="#30363d", name="#f0f6fc", sub="#8b949e",
                 tag="#79c0ff", role="#e6edf3", prompt="#3fb950", cmd="#e6edf3", dot="#e3b341",
                 fn="#79c0ff", val="#8b949e", pass_bg="#238636", pass_fg="#ffffff"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", border="#d0d7de", name="#1f2328", sub="#59636e",
                  tag="#0969da", role="#1f2328", prompt="#1a7f37", cmd="#1f2328", dot="#bf8700",
                  fn="#0969da", val="#59636e", pass_bg="#1f883d", pass_fg="#ffffff"),
}

ROWS = [  # values longer than ~48 monospace chars wrap onto a second line
    ("focus()", ["geospatial ML · graph algorithms", "· geospatial agent tools"]),
    ("domain()", ["connectivity · telecom · infrastructure", "· climate · network telemetry"]),
    ("stack()", ["PyTorch · GeoPandas · PostGIS · Earth Engine", "· LLM agents"]),
    ("oss()", ["giga-spatial · 35+ releases · open-source lead"]),
    ("training()", ["BSc IE, METU · MSc Data Science coursework, LMU"]),
    ("path()", ["Izmir → Ankara → Istanbul → Coimbra", "→ Munich → Berlin → Barcelona"]),
]
MAX_CHARS = 48
assert all(len(v) <= MAX_CHARS for _, vs in ROWS for v in vs), "wrap long rows onto another line"


def t(x, y, s, fill, size, font=MONO, weight="400", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{escape(font, {chr(39): "&apos;"})}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')

def header(theme):
    c = THEMES[theme]
    W = 1000
    extra = sum(len(v) - 1 for _, v in ROWS)
    H = 340 + 21 * (extra - 1)  # base layout fits one wrapped row
    dy = (H - 340) // 2  # keep the identity block vertically centred
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Utku Can Öztürk. Geospatial AI, connectivity and open source. AI Researcher / Data Scientist at UNICEF Giga.">',
         '<title>Utku Can Öztürk, AI Researcher / Data Scientist, UNICEF Giga</title>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{c["bg"]}" stroke="{c["border"]}"/>',
         f'<path d="M0.5 36 V14.5 A14 14 0 0 1 14.5 0.5 H{W-14.5} A14 14 0 0 1 {W-0.5} 14.5 V36 Z" fill="{c["bar"]}"/>',
         f'<line x1="0.5" y1="36" x2="{W-0.5}" y2="36" stroke="{c["border"]}"/>']
    for i, col in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        o.append(f'<circle cx="{22+i*18}" cy="18" r="5.5" fill="{col}"/>')
    o += [t(84, 23, "~/utkucanozturk", c["sub"], 13), t(W-24, 23, "run 1 of 1", c["sub"], 13, anchor="end")]
    # left: identity
    o += [t(40, 124 + dy, "Utku Can", c["name"], 38, SANS, "700"),
          t(40, 162 + dy, "Geospatial AI · Connectivity · Open Source", c["tag"], 14, MONO, "600"),
          t(40, 222 + dy, "AI Researcher / Data Scientist", c["role"], 19, SANS, "600"),
          t(40, 250 + dy, "UNICEF Digital Inclusion & Giga", c["role"], 19, SANS, "600"),
          t(40, 290 + dy, "Barcelona", c["sub"], 14, SANS)]
    o.append(f'<line x1="436" y1="64" x2="436" y2="{H-32}" stroke="{c["border"]}"/>')
    # right: trace
    x, y = 462, 78
    o += [t(x, y, "$", c["prompt"], 14, weight="700"),
          t(x+16, y, "gigaspatial profile --subject utku-can-ozturk", c["cmd"], 14)]
    y += 34
    for fn, vals in ROWS:
        o.append(f'<circle cx="{x+4}" cy="{y-4.5}" r="3.5" fill="{c["dot"]}"/>')
        o.append(t(x+16, y, fn, c["fn"], 13))
        for k, v in enumerate(vals):
            o.append(t(x+116, y + k*21, v, c["val"], 13))
        y += 26 + 21*(len(vals)-1)
    y += 12
    o.append(f'<rect x="{x}" y="{y-15}" width="50" height="22" rx="5" fill="{c["pass_bg"]}"/>')
    o.append(t(x+25, y+1, "PASS", c["pass_fg"], 12, weight="700", anchor="middle"))
    o.append(t(x+62, y+1, "6/6 checks · routed along real roads", c["sub"], 13))
    o.append('</svg>')
    (OUT / f"header-{theme}.svg").write_text("\n".join(o) + "\n", encoding="utf-8")

# icon drawers: (x0, y0) is the top-left of a 16x16 box
def icon_globe(x, y, col):
    cx, cy = x+8, y+8
    return (f'<g fill="none" stroke="{col}" stroke-width="1.5"><circle cx="{cx}" cy="{cy}" r="7"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="3" ry="7"/><line x1="{x+1}" y1="{cy}" x2="{x+15}" y2="{cy}"/></g>')

def icon_box(label, size):
    def draw(x, y, col, bg):
        return (f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{col}"/>'
                + t(x+8, y+12, label, bg, size, SANS, "700", "middle"))
    return draw

def icon_branch(x, y, col):
    return (f'<g fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round">'
            f'<circle cx="{x+4}" cy="{y+3}" r="2"/><circle cx="{x+4}" cy="{y+13}" r="2"/><circle cx="{x+12}" cy="{y+5}" r="2"/>'
            f'<line x1="{x+4}" y1="{y+5}" x2="{x+4}" y2="{y+11}"/><path d="M{x+12} {y+7} C{x+12} {y+10} {x+4} {y+9} {x+4} {y+11}"/></g>')

BUTTONS = [  # name, dark colour, light colour, icon
    ("website", "#3fb950", "#1a7f37", lambda x, y, col, bg: icon_globe(x, y, col)),
    ("linkedin", "#4c8dff", "#0a66c2", icon_box("in", 10.5)),
    ("openreview", "#f0883e", "#bc4c00", icon_box("OR", 8)),
    ("github", "#bc8cff", "#8250df", lambda x, y, col, bg: icon_branch(x, y, col)),
]

def button(name, col, theme):
    c = THEMES[theme]
    cw = 8.4  # approx advance of a 14px monospace glyph
    w = round(34 + 16 + cw * (len(name) + 2) + 6)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 32" width="{w}" height="32" role="img" aria-label="{name}">',
         f'<title>{name}</title>',
         f'<rect x="0.5" y="0.5" width="{w-1}" height="31" rx="6" fill="{c["bg"]}"/>',
         f'<rect x="0.5" y="0.5" width="{w-1}" height="31" rx="6" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".6"/>',
         BUTTONS_ICON[name](11, 8, col, c["bg"]),
         t(34, 21, "--", c["sub"], 14, weight="500"),
         t(34 + 2*cw, 21, name, col, 14, weight="500"),
         '</svg>']
    (OUT / f"{name}-{theme}.svg").write_text("\n".join(o) + "\n", encoding="utf-8")

BUTTONS_ICON = {n: f for n, _, _, f in BUTTONS}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for th in THEMES:
        header(th)
    for n, dark, light, _ in BUTTONS:
        button(n, dark, "dark")
        button(n, light, "light")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
