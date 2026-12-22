"""Builds the cards in the README (assets/cards/): what I run, and my Minecraft plugins.

Each card is its own picture so that each can be a link. Logos come from the
portfolio repo (the one-colour files of the strip on aki.sh), icons from the
plugins' repositories, shrunk with macOS's sips.

    python3 tools/cards.py            # PORTFOLIO=~/portfolio, PLUGINS=~/MinecraftDev by default

Edit SERVICES and PLUGINS to change what is listed, then the links in README.md.
"""
import base64
import os
import pathlib
import re
import subprocess
import tempfile
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets/cards"
LOGOS = pathlib.Path(os.environ.get("PORTFOLIO", pathlib.Path.home() / "portfolio")) / "public/brands/services"
REPOS = pathlib.Path(os.environ.get("PLUGINS", pathlib.Path.home() / "MinecraftDev"))
W = 420
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Hiragino Sans', 'Noto Sans JP', 'Yu Gothic UI', Meiryo, 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

# file, logo height, name to write beside a logo without letters, address, Japanese, English
SERVICES = [
    ("seeqk", 25, "", "seeqk.com", "投票で機能が決まっていく SNS", "A social network shaped by votes"),
    ("atlas", 26, "", "atlas.aki.sh", "世界のライブカメラを集めた地図", "A map of live cameras around the world"),
    ("craftmcp", 26, "", "craftmcp.aki.sh", "AI に Minecraft サーバーの構築と管理を任せる", "Minecraft servers built and run by AI assistants"),
    ("cordpilot", 26, "", "cordpilot.aki.sh", "AI に Discord サーバーの管理を頼める Bot", "A bot that lets AI run your Discord server"),
    ("craftshelf", 28, "", "shelf.aki.sh", "自作の Minecraft プラグインを配布するサイト", "Where I publish my Minecraft plugins"),
    ("net", 26, "net.aki.sh", "net.aki.sh", "IP・DNS・メールの設定を調べるツール", "Checks for IP, DNS and mail settings"),
]
# repository, name, Japanese, English
PLUGINS = [
    ("LuckyCasino", "Lucky Casino", "スロットからルーレットまで、カジノのゲーム 10 種", "Ten casino games, from slots to roulette"),
    ("BallastEconomy", "Ballast Economy", "経済、仕事、取引、土地をひとつに", "Economy, jobs, trading and land in one plugin"),
    ("BoundGrave", "BoundGrave", "死んだ場所にお墓を立て、アイテムを残す", "A grave keeps your items where you died"),
    ("BoundPack", "BoundPack", "プレイヤーのデータに保存されるバックパック", "A backpack saved with the player's data"),
    ("JapaneseChat", "JapaneseChat", "ローマ字のチャットに日本語の読みを添える", "Adds the Japanese reading to romaji chat"),
    ("ServerTransfer", "ServerTransfer", "メニューから別のサーバーへ。プロキシは不要", "Move to other servers from a menu, no proxy"),
    ("TickCapacity", "TickCapacity", "サーバーで快適に遊べる人数を見積もる", "Estimates how many players a server can hold"),
]
THEMES = {
    "dark": {"ink": "#f0f6fc", "muted": "#9198a1", "line": "#3d444d"},
    "light": {"ink": "#1f2328", "muted": "#59636e", "line": "#d1d9e0"},
}


def text(x: float, y: float, s: str, size: float, fill: str, extra: str = "", font: str = SANS) -> str:
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}"{extra}>{escape(s)}</text>'


def frame(t: dict, height: int, inner: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}">'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="12" fill="none" stroke="{t["line"]}"/>{inner}</svg>'
    )


def logo(slug: str, ink: str, height: float, y: float) -> tuple[str, float]:
    svg = (LOGOS / f"{slug}.svg").read_text()
    x0, y0, w, h = map(float, re.search(r'viewBox="([^"]+)"', svg)[1].split())
    # craftshelf's drawing is a mask with its own greys: only the sheet behind it takes the ink
    svg = svg.replace('mask="url(#m)"/>', f'mask="url(#m)" fill="{ink}"/>') if "<mask" in svg else re.sub(r'fill="#[0-9a-fA-F]{3,6}"', f'fill="{ink}"', svg)
    width = height * w / h
    uri = base64.b64encode(svg.encode()).decode()
    return f'<image href="data:image/svg+xml;base64,{uri}" x="24" y="{y}" width="{width:.1f}" height="{height}"/>', width


def service(t: dict, slug: str, height: float, name: str, address: str, ja: str, en: str) -> str:
    picture, width = logo(slug, t["ink"], height, 37 - height / 2)
    inner = picture + (text(24 + width + 8, 43.5, name, 18, t["ink"], ' font-weight="600"') if name else "")
    if address != name:
        inner += text(W - 24, 41.5, address, 12, t["muted"], ' text-anchor="end"', MONO)
    return frame(t, 118, inner + text(24, 79, ja, 14, t["ink"]) + text(24, 99, en, 12.5, t["muted"]))


def plugin(t: dict, repo: str, name: str, ja: str, en: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        small = pathlib.Path(tmp) / "icon.png"
        subprocess.run(["sips", "-Z", "104", str(REPOS / repo / ".github/icon.png"), "--out", str(small)], check=True, capture_output=True)
        icon = base64.b64encode(small.read_bytes()).decode()
    return frame(t, 88, (
        '<clipPath id="i"><rect x="18" y="18" width="52" height="52" rx="10"/></clipPath>'
        f'<image href="data:image/png;base64,{icon}" x="18" y="18" width="52" height="52" clip-path="url(#i)"/>'
        + text(86, 32, name, 14.5, t["ink"], ' font-weight="600"') + text(86, 52, ja, 12.5, t["ink"]) + text(86, 70, en, 11.5, t["muted"])
    ))


def more(t: dict) -> str:
    return frame(t, 88, text(24, 40, "すべて CraftShelf で配布しています", 14, t["ink"], ' font-weight="600"')
                 + text(24, 62, "All of them are on CraftShelf", 12, t["muted"]) + text(W - 24, 51, "→", 18, t["muted"], ' text-anchor="end"'))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        for s in SERVICES:
            (OUT / f"{s[0]}-{theme}.svg").write_text(service(t, *s))
        for p in PLUGINS:
            (OUT / f"{p[0].lower()}-{theme}.svg").write_text(plugin(t, *p))
        (OUT / f"more-{theme}.svg").write_text(more(t))
    print(len(list(OUT.glob("*.svg"))), "cards,", sum(f.stat().st_size for f in OUT.glob("*.svg")) // 1024, "KB")


if __name__ == "__main__":
    main()
