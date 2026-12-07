"""Draw the profile panel: a feature-phone LCD showing 53 weeks of contributions.

Run by .github/workflows/panel.yml once a day. Needs GITHUB_TOKEN.
Writes panel-light.svg and panel-dark.svg in the repository root.
"""

import json
import os
import sys
import urllib.request

LOGIN = os.environ.get("PANEL_LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER", "Nikish-codes")
NAME = "NIKISH BISHNOI"

COLS, ROWS = 192, 68
LEFT, RIGHT = 12, 180
CELL, DOT, PAD = 10, 8.4, 40

THEMES = {
    "light": {
        "page": "#c5cdb1",
        "edge": "#a9b294",
        "ghost": "#26301f",
        "ghost_opacity": 0.055,
        "lit": "#1c2618",
        "shadow_opacity": 0.2,
        "glare": "#ffffff",
        "glare_opacity": 0.22,
    },
    "dark": {
        "page": "#12235c",
        "edge": "#1d3582",
        "ghost": "#ffffff",
        "ghost_opacity": 0.035,
        "lit": "#e3ebff",
        "shadow_opacity": 0.0,
        "glare": "#5f86ff",
        "glare_opacity": 0.2,
    },
}

FONT = {
    "A": ".###. #...# #...# ##### #...# #...# #...#",
    "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.",
    "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.",
    "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.",
    "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "N": "#...# ##..# #.#.# #..## #...# #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#",
    "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#",
    "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.",
    "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####",
    "3": "##### ...#. ..#.. ...#. ....# #...# .###.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": "..##. .#... #.... ####. #...# #...# .###.",
    "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ...#. .##..",
    "-": "..... ..... ..... ##### ..... ..... .....",
    ".": "..... ..... ..... ..... ..... .##.. .##..",
    "/": "....# ...#. ...#. ..#.. .#... .#... #....",
    " ": "..... ..... ..... ..... ..... ..... .....",
}


def fetch(login, token):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount } }
          }
        }
      }
    }"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-panel"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    calendar = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]]
    return calendar["totalContributions"], weeks


def text_width(text, scale=1):
    return (len(text) * 6 - 1) * scale


def put_text(pixels, text, x, y, scale=1):
    for i, char in enumerate(text.upper()):
        rows = FONT.get(char, FONT[" "]).split()
        for r, row in enumerate(rows):
            for c, mark in enumerate(row):
                if mark != "#":
                    continue
                for dy in range(scale):
                    for dx in range(scale):
                        pixels.add((x + (i * 6 + c) * scale + dx, y + r * scale + dy))


def path(pixels):
    half = (CELL - DOT) / 2
    return "".join(
        f"M{PAD + x * CELL + half:g} {PAD + y * CELL + half:g}h{DOT}v{DOT}h-{DOT}z"
        for x, y in sorted(pixels)
    )


def build(total, weeks):
    frame, bars = set(), set()

    for i, height in enumerate((1, 3, 5, 7)):
        for dx in range(2):
            for dy in range(height):
                frame.add((LEFT + i * 3 + dx, 10 - dy))
    put_text(frame, f"GITHUB.COM/{LOGIN}", LEFT + 15, 4)
    for x in range(LEFT, RIGHT):
        frame.add((x, 13))

    put_text(frame, NAME, LEFT, 18, scale=2)

    base, top = 53, 37
    for x in range(LEFT, RIGHT, 2):
        frame.add((x, base + 1))
    peak = max(weeks) or 1
    span = base - top + 1
    start = RIGHT - len(weeks) * 3 + 1
    for i, count in enumerate(weeks):
        if count <= 0:
            continue
        height = max(1, round(count / peak * span))
        for dx in range(2):
            for dy in range(height):
                bars.add((start + i * 3 + dx, base - dy))

    put_text(frame, f"{len(weeks)} WEEKS", LEFT, 57)
    label = f"{total} CONTRIBUTIONS"
    put_text(frame, label, RIGHT - text_width(label), 57)
    return frame, bars, (start, top, len(weeks) * 3, span)


def svg(theme, frame, bars, area, summary):
    t = THEMES[theme]
    width, height = COLS * CELL + PAD * 2, ROWS * CELL + PAD * 2
    ax, ay, aw, ah = area
    cover_x, cover_y = PAD + ax * CELL, PAD + ay * CELL
    cover_w, cover_h = aw * CELL, ah * CELL
    shadow = (
        f'<use href="#f" transform="translate(1.8 1.8)" opacity="{t["shadow_opacity"]}"/>'
        f'<use href="#b" transform="translate(1.8 1.8)" opacity="{t["shadow_opacity"]}"/>'
        if t["shadow_opacity"]
        else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{summary}">
<title>{summary}</title>
<defs>
<pattern id="g" x="{PAD}" y="{PAD}" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse"><rect x="{(CELL - DOT) / 2}" y="{(CELL - DOT) / 2}" width="{DOT}" height="{DOT}" fill="{t['ghost']}" fill-opacity="{t['ghost_opacity']}"/></pattern>
<linearGradient id="s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['glare']}" stop-opacity="{t['glare_opacity']}"/><stop offset=".55" stop-color="{t['glare']}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{width}" height="{height}" rx="36"/></clipPath>
<path id="f" d="{path(frame)}"/>
<path id="b" d="{path(bars)}"/>
</defs>
<style>
.w{{animation:w 1.5s steps({aw // 3}) .35s both}}
@keyframes w{{from{{transform:translateX(0);visibility:visible}}to{{transform:translateX({cover_w}px);visibility:visible}}}}
@media (prefers-reduced-motion:reduce){{.w{{animation:none}}}}
</style>
<g clip-path="url(#c)">
<rect width="{width}" height="{height}" fill="{t['page']}"/>
<rect x="{PAD}" y="{PAD}" width="{COLS * CELL}" height="{ROWS * CELL}" fill="url(#g)"/>
{shadow}
<use href="#f" fill="{t['lit']}"/>
<use href="#b" fill="{t['lit']}"/>
<svg x="{cover_x}" y="{cover_y}" width="{cover_w}" height="{cover_h + 2}" viewBox="{cover_x} {cover_y} {cover_w} {cover_h + 2}">
<g class="w" style="visibility:hidden"><rect x="{cover_x}" y="{cover_y}" width="{cover_w}" height="{cover_h + 2}" fill="{t['page']}"/><rect x="{cover_x}" y="{cover_y}" width="{cover_w}" height="{cover_h}" fill="url(#g)"/></g>
</svg>
<rect width="{width}" height="{height}" fill="url(#s)"/>
</g>
<rect x="1.5" y="1.5" width="{width - 3}" height="{height - 3}" rx="35" fill="none" stroke="{t['edge']}" stroke-width="3"/>
</svg>
"""


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN.")
    total, weeks = fetch(LOGIN, token)
    frame, bars, area = build(total, weeks)
    summary = f"{NAME.title()} on GitHub: {total} contributions in the last {len(weeks)} weeks."
    for theme in THEMES:
        with open(f"panel-{theme}.svg", "w", encoding="utf-8") as out:
            out.write(svg(theme, frame, bars, area, summary))
    print(summary)


if __name__ == "__main__":
    main()
