"""A wall in which every block is one contribution, in the order they happened.
Reads contributions.json, which contributions_data.py writes."""
import json
from datetime import date

from kit import *

DATA = json.loads((HERE / "contributions.json").read_text())
YEARS = {int(year): one for year, one in DATA["years"].items()}
SHADES = ["#6B3110", "#B8480A", "#FF7A1A", "#FFB067", "#FFF0DC"]


def wall(file, w, wide):
    total = sum(one["total"] for one in YEARS.values())
    commits = sum(one["totalCommitContributions"] for one in YEARS.values())
    since = date.fromisoformat(DATA["since"])
    start = f"{since:%B} {since.year}"
    m = 24 if wide else 16
    cols = 53 if wide else 27
    while total / cols > (12 if wide else 20):
        cols += 10
    rows = math.ceil(total / cols)
    k = (w - 2 * m) / cols
    top = 146 if wide else 232
    foot = top + (rows + 1) * k
    h = math.ceil(foot + 46)
    p = Picture(w, h, f"{total} contributions on GitHub since {start}. " + ". ".join(f"{y}: {one['total']}" for y, one in YEARS.items()))
    dots(p)

    big = f"{total:,}"
    size = 112 if wide else 104
    p.add(p.text(big, m - 5, 104, size, "serif", ORANGE))
    x = m + width(big, "serif", size) + 12 if wide else m
    y = 74 if wide else 134
    p.add(p.text("contributions on GitHub", x, y, 19, "text", CREAM), p.text(f"since {start}", x, y + 26, 19, "text", SOFT))
    facts = [(f"{commits:,}", "commits"), (str(DATA["repositories"]), "public repositories")]
    if wide:
        x = w - m
        for value, words in reversed(facts):
            long = max(width(value, "serif", 48), width(words, "text", 15))
            p.add(p.text(value, x - long, 74, 48, "serif", CREAM), p.text(words, x - long, 100, 15, "text", SOFT))
            x -= long + 34
    else:
        x = m
        for value, words in facts:
            p.add(p.text(value, x, 208, 36, "serif", CREAM))
            x += width(value, "serif", 36) + 8
            p.add(p.text(words, x, 206, 15, "text", SOFT))
            x += width(words, "text", 15) + 22

    years = [year for year, one in YEARS.items() for _ in range(one["total"])]
    shade = {year: SHADES[(i + max(0, len(SHADES) - len(YEARS))) % len(SHADES)] for i, year in enumerate(YEARS)}
    # the colour of the newest year is always the brightest
    for year, color in shade.items():
        p.defs.append(
            f'<g id="b{year}"><rect x=".05" y=".05" width=".9" height=".9" rx=".16" fill="{color}"/>'
            f'<rect x=".05" y=".78" width=".9" height=".17" rx=".085" fill="{INK}" opacity=".35"/><rect x=".17" y=".14" width=".3" height=".1" rx=".05" fill="#fff" opacity=".4"/></g>'
        )
    p.css.append(
        f".d{{animation:d .45s cubic-bezier(.5,0,.9,.6) backwards}}@keyframes d{{from{{transform:translateY({n(-h / k)}px)}}}}"
        ".l{opacity:0;animation:l .5s}@keyframes l{from{opacity:.9}}"
    )
    p.add(f'<g transform="translate({m} {n(top)}) scale({n(k)})">')
    pace = min(0.055, 5.5 / max(total / 3.2, 1))
    clock, i, piece = 0.5, 0, 0
    for row in range(rows):
        end = min((row + 1) * cols, total)
        parts = []
        while i < end:
            size = min(1 + int(noise(piece * 3.3) * 5), end - i)
            parts.append((i, size))
            i += size
            piece += 1
        # a line does not fill from left to right
        for j, (first, size) in sorted(enumerate(parts), key=lambda one: noise(one[0] * 7.7 + row)):
            y = rows - row
            uses = "".join(f'<use href="#b{years[b]}" x="{b % cols}" y="{y}"/>' for b in range(first, first + size))
            p.add(f'<g class="d" style="animation-delay:{n(clock)}s">{uses}</g>')
            clock += pace
        if end - row * cols == cols:
            p.add(f'<rect class="l" style="animation-delay:{n(clock + 0.4)}s" y="{rows - row}" width="{cols}" height="1" fill="#FFF6EA"/>')
    p.add("</g>", f'<path d="M{m} {n(foot + 3)}H{w - m}" stroke="#5A4938"/>')
    x = m
    for year, one in YEARS.items():
        words = f"{year}  {one['total']}"
        p.add(f'<rect x="{n(x)}" y="{n(foot + 18)}" width="12" height="12" rx="2.500" fill="{shade[year]}"/>', p.text(words, x + 18, foot + 28.5, 13, "mono", SOFT))
        x += 18 + width(words, "mono", 13) + (26 if wide else 13)
    if wide:
        p.add(p.text("1 block = 1 contribution", w - m, foot + 28.5, 13, "mono", DIM, "end"))
    p.save(file)


wall("contributions.svg", 820, True)
wall("contributions-small.svg", 400, False)
