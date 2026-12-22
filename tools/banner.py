"""Builds the README banner (assets/banner-{dark,light}.svg): my name, with colours that
keep flowing through the letters, and beside it my motto and the address of my site.

The letters are Geist, the font of aki.sh. A README image cannot fetch a font, so the
file carries its own copy. People who ask for less motion get the colours standing still.

    python3 tools/banner.py            # PORTFOLIO=~/portfolio by default
"""
import base64
import os
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONT = pathlib.Path(os.environ.get("PORTFOLIO", pathlib.Path.home() / "portfolio")) / "node_modules/@fontsource-variable/geist/files/geist-latin-wght-normal.woff2"
W, H = 1280, 206
WAVE, SECONDS = 560, 4  # length of one run through the colours, and how long it takes to pass

# text, quiet text, the colours in order (the last one leads back to the first)
THEMES = {
    "dark": ("#f0f6fc", "#9198a1", ["#ffc24a", "#ff6a2c", "#ff2f6d", "#ff6a2c"]),
    "light": ("#1f2328", "#59636e", ["#ffa51f", "#f4511e", "#e01e5a", "#f4511e"]),
}


def build(ink: str, muted: str, colors: list[str]) -> str:
    font = base64.b64encode(FONT.read_bytes()).decode()
    stops = "".join(f'<stop offset="{i / len(colors):.2f}" stop-color="{c}"/>' for i, c in enumerate([*colors, colors[0]]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><style>
@font-face{{font-family:Geist;font-weight:100 900;src:url(data:font/woff2;base64,{font}) format("woff2")}}
.name{{font:700 256px Geist,sans-serif;letter-spacing:-.05em}}.site{{font:500 40px Geist,sans-serif;letter-spacing:-.01em}}
.tag{{font:600 40px -apple-system,BlinkMacSystemFont,'Hiragino Sans','Noto Sans JP','Yu Gothic UI',Meiryo,sans-serif}}
.flow{{animation:flow {SECONDS}s linear infinite}}@keyframes flow{{to{{transform:translateX({WAVE}px)}}}}
@media (prefers-reduced-motion:reduce){{.flow{{animation:none}}}}
</style><defs><clipPath id="name"><text x="-2" y="194" class="name">Aki</text></clipPath>
<linearGradient id="colors" gradientUnits="userSpaceOnUse" x2="{WAVE}" spreadMethod="repeat">{stops}</linearGradient></defs>
<g clip-path="url(#name)"><g class="flow"><path d="M-{WAVE + 200} 0H{WAVE}V{H}H-{WAVE + 200}z" fill="url(#colors)"/></g></g>
<text x="412" y="190" class="tag" fill="{ink}">好きなものを作る。それだけ。</text><text x="413" y="128" class="site" fill="{muted}">aki.sh</text></svg>"""


if __name__ == "__main__":
    for name, theme in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(build(*theme))
