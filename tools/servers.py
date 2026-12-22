"""Builds the server card (assets/servers-{dark,light}.svg): the cities and how many
servers each has, and a map on which lights travel from Tokyo to the others.
People who ask for less motion get a still map.

    python3 tools/servers.py

Edit CITIES when a server comes or goes (the same places as aki.sh/servers).
"""
import json
import pathlib

from stats import MONO, SANS, W, card

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
MAP = json.loads((HERE / "worlddots.json").read_text())
CELL = 4.4  # size of one dot of the map
MAP_X, MAP_Y, ROWS = W - 28 - MAP["cols"] * CELL, 58, 43  # the rows below hold only ocean

# name, country, latitude, longitude, servers, how high its line from Tokyo bends
CITIES = [
    ("Tokyo", "JP", 35.68, 139.69, 3, 0),
    ("Osaka", "JP", 34.69, 135.5, 1, 12),
    ("Singapore", "SG", 1.35, 103.82, 2, 32),
    ("Amsterdam", "NL", 52.37, 4.9, 1, 62),
    ("Phoenix", "US", 33.45, -112.07, 1, 96),
]
LOOP = 5
THEMES = {
    "dark": {"ink": "#f0f6fc", "muted": "#9198a1", "line": "#3d444d", "dot": "#30363d", "pin": "#ff6a2c"},
    "light": {"ink": "#1f2328", "muted": "#59636e", "line": "#d1d9e0", "dot": "#ccd3da", "pin": "#f4511e"},
}


def place(name: str, lat: float, lon: float) -> tuple[float, float]:
    deg = 360 / MAP["cols"]
    nudge = {"Tokyo": 4, "Osaka": -4}.get(name, 0)  # the two would touch
    return MAP_X + (lon + 180) / deg * CELL + nudge, MAP_Y + (MAP["latTop"] - lat) / deg * CELL


def build(t: dict) -> str:
    dots = "".join(
        f"M{MAP_X + c * CELL + CELL / 2:.1f} {MAP_Y + r * CELL + CELL / 2:.1f}h0"
        for r, row in enumerate(MAP["data"][:ROWS])
        for c, bit in enumerate("".join(bin(int(h, 16))[2:].zfill(4) for h in row)) if bit == "1")
    at = [place(name, lat, lon) for name, _, lat, lon, _, _ in CITIES]
    x0, y0 = at[0]
    lines = rows = pins = ""
    for i, ((name, country, _, _, count, bend), (x, y)) in enumerate(zip(CITIES, at)):
        if i:
            d = f"M{x0:.1f} {y0:.1f}Q{(x0 + x) / 2:.1f} {(y0 + y) / 2 - bend:.1f} {x:.1f} {y:.1f}"
            lines += f'<path d="{d}" class="way"/><path d="{d}" class="light" pathLength="100" style="animation-delay:{i * .8:.1f}s"/>'
        pins += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="{t["pin"]}"/>'
        ly = 88 + i * 34
        rows += (f'<text x="28" y="{ly}" font-family="{SANS}" font-size="15" fill="{t["ink"]}">{name}'
                 f'<tspan font-family="{MONO}" font-size="12" fill="{t["muted"]}" dx="7">{country}</tspan></text>'
                 f'<text x="184" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{t["muted"]}">{count}</text>')
    style = (
        f'<style>.way,.light{{stroke:{t["pin"]};fill:none}}.way{{stroke-opacity:.28}}'
        f".light{{stroke-width:2;stroke-linecap:round;stroke-dasharray:10 200;stroke-dashoffset:11;opacity:0;animation:go {LOOP}s cubic-bezier(.45,.05,.4,1) infinite}}"
        "@keyframes go{0%{stroke-dashoffset:11;opacity:0}5%{opacity:1}26%{opacity:1}32%,100%{stroke-dashoffset:-100;opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.light{animation:none}}</style>")
    total = sum(c[4] for c in CITIES)
    return card(t, 266, "SERVERS", f"{total} in {len(CITIES)} cities",
                f'{style}<path d="{dots}" stroke="{t["dot"]}" stroke-width="2" stroke-linecap="round"/>{lines}{pins}{rows}')


if __name__ == "__main__":
    for name, theme in THEMES.items():
        (OUT / f"servers-{name}.svg").write_text(build(theme))
