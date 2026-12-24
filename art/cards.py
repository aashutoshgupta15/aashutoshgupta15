"""One card for each project. The drawing tells what is special about it."""
from kit import *


def card(file, w, title, lines, foot, draw, wide):
    h = 220 if wide else 330
    p = Picture(w, h, f"{title}. {' '.join(lines)}")
    dots(p)
    m, x0, y0 = (28, 0, 0) if wide else (18, 0, 168)
    p.add(p.text(title, m, y0 + (72 if wide else 34), 50 if wide else 42, "serif", CREAM))
    size, step = (17, 25) if wide else (16.5, 24)
    p.add(*(p.text(line, m, y0 + (108 if wide else 66) + i * step, size, "text", SOFT) for i, line in enumerate(lines)))
    p.add(p.text(foot, m, h - (28 if wide else 20), 13, "mono", ORANGE))
    # the drawing has 380 by 220, or 400 by 168
    p.add(f'<g transform="translate({w - 390 if wide else 0} 0)">')
    draw(p, 390 if wide else 400, 220 if wide else 160)
    p.add("</g>")
    p.save(file)


def oddpixels(p, w, h):
    cols, rows, g = 11, 6, 24
    x0, y0 = (w - cols * g) / 2 + 6, (h - rows * g) / 2
    if h < 200:
        g = 21
        x0, y0 = (w - cols * g) / 2, 20
    hole = (7, 2)
    p.css.append(
        ".p{animation:p 6s infinite}@keyframes p{0%,58%{opacity:1;transform:none}63%{opacity:.35;transform:scale(.72)}72%,100%{opacity:1;transform:none}}"
        ".p{transform-box:fill-box;transform-origin:center}"
        "#stray{transform-box:fill-box;transform-origin:center;animation:stray 6s infinite}"
        "@keyframes stray{0%,18%{transform:translate(58px,70px) rotate(24deg)}30%{transform:translate(64px,58px) rotate(14deg)}"
        "50%{transform:translate(2px,-10px) rotate(-6deg)}56%,88%{transform:none}100%{transform:translate(58px,70px) rotate(24deg)}}"
    )
    for y in range(rows):
        for x in range(cols):
            if (x, y) == hole:
                continue
            far = math.hypot(x - hole[0], y - hole[1])
            p.add(f'<rect class="p" style="animation-delay:{n(far * 0.06)}s" x="{n(x0 + x * g)}" y="{n(y0 + y * g)}" width="{g - 3}" height="{g - 3}" fill="{CREAM}"/>')
    hx, hy = x0 + hole[0] * g, y0 + hole[1] * g
    p.add(
        f'<rect x="{n(hx + 1)}" y="{n(hy + 1)}" width="{g - 5}" height="{g - 5}" fill="none" stroke="{ORANGE}" stroke-width="1.500" stroke-dasharray="4 3"/>',
        f'<rect id="stray" x="{n(hx)}" y="{n(hy)}" width="{g - 3}" height="{g - 3}" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/>',
    )


def encore(p, w, h):
    # fifty requests, as in the test of the repository, and one ticket
    top, step = (26, 17) if h > 200 else (18, 13)
    gate = w - 128
    mid = top + 4.5 * step
    win = 23
    p.css.append(
        ".q{animation:q 5s cubic-bezier(.5,0,.8,1) infinite}@keyframes q{0%{transform:translateX(-300px);opacity:0}8%{opacity:1}30%,90%{transform:none;opacity:1}100%{transform:none;opacity:0}}"
        f"#win{{animation:win 5s cubic-bezier(.5,0,.3,1) infinite}}@keyframes win{{0%{{transform:translate({n(-gate - 20)}px,0);opacity:0}}8%{{opacity:1}}30%{{transform:translateX(-62px)}}44%,90%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}"
        ".late{animation:late 5s infinite}@keyframes late{0%,44%{opacity:0}48%,90%{opacity:1}100%{opacity:0}}"
    )
    s = 9 if h > 200 else 8
    i = 0
    for col in range(5):
        for row in range(10):
            i += 1
            if i == win:
                continue
            x, y = gate - 22 - col * 26, top + row * step
            p.add(f'<rect class="q" style="animation-delay:{n(noise(i) * 0.35)}s" x="{n(x)}" y="{n(y - s / 2)}" width="{s}" height="{s}" rx="2" fill="{SOFT}" fill-opacity="{n(0.95 - col * 0.14)}"/>')
    # the gate, open by exactly one
    a, b = top - 12, top + 9 * step + 12
    p.add(f'<path d="M{gate} {n(a)}V{n(mid - 13)}M{gate} {n(mid + 13)}V{n(b)}" stroke="{CREAM}" stroke-width="3" stroke-linecap="round"/>')
    p.add(
        f'<rect id="win" x="{gate + 24}" y="{n(mid - 7)}" width="14" height="14" rx="3" fill="{ORANGE}"/>',
        f'<g class="late">{p.text("201", gate + 48, mid + 5.5, 16, "mono", ORANGE)}</g>',
        f'<g class="late">{p.text("49 × 409", gate - 73, b + 20 if h > 200 else b + 16, 13, "mono", DIM, "middle")}</g>',
    )


def graphicgig(p, w, h):
    # thirty-six contributors, one main
    y1, y2 = (18, h - 18) if h > 200 else (10, h - 8)
    mid = h / 2
    end = w - 70
    p.css.append(".g{stroke-dasharray:14 400;animation:g 4s linear infinite}@keyframes g{from{stroke-dashoffset:14}to{stroke-dashoffset:-400}}")
    lines = []
    for i in range(36):
        y = y1 + (y2 - y1) * i / 35
        join = 120 + (abs(i - 17.5) / 17.5) ** 0.8 * 150
        lines.append(f"M20 {n(y)}H{n(20 + 24 + noise(i) * 26)}C{n(join)} {n(y)} {n(join - 10)} {n(mid)} {n(join + 40)} {n(mid)}")
    p.add(f'<path d="{"".join(lines)}" fill="none" stroke="{SOFT}" stroke-opacity=".42" stroke-width="1.200"/>')
    p.add(f'<path d="M150 {n(mid)}H{end}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>')
    for i, line in enumerate(lines):
        if i % 2 == 0:
            p.add(f'<path class="g" style="animation-delay:{n(-noise(i + 3) * 4)}s" d="{line}" fill="none" stroke="{ORANGE}" stroke-width="2.500" stroke-linecap="round"/>')
    p.add(
        "".join(f'<circle cx="20" cy="{n(y1 + (y2 - y1) * i / 35)}" r="1.900" fill="{CREAM}"/>' for i in range(36)),
        f'<circle cx="{end}" cy="{n(mid)}" r="11" fill="{INK}" stroke="{ORANGE}" stroke-width="4"/>',
        p.text("main", end, mid + 34, 13, "mono", ORANGE, "middle"),
    )


CARDS = [
    ("oddpixels", "Oddpixels", ["Animated UI components for React", "and HTML. Open source, one file each,", "all a little different by design."], "aashutoshgupta15/odd.pixels", oddpixels),
    ("encore", "Encore", ["A ticketing platform in microservices.", "50 requests race for the last ticket,", "and exactly one of them gets it."], "Node.js  PostgreSQL  Redis  React", encore),
    ("graphicgig", "GraphicGig", ["An OpenCode project I maintained:", "167 pull requests merged", "from 36 contributors."], "opencodeiiita/GraphicGig", graphicgig),
]
for file, title, lines, foot, draw in CARDS:
    card(f"{file}.svg", 820, title, lines, foot, draw, True)
    card(f"{file}-small.svg", 400, title, lines, foot, draw, False)

# ---- the buttons
for file, words, main in [("portfolio", "Portfolio", True), ("linkedin", "LinkedIn", False), ("components", "Components", False)]:
    long = math.ceil(width(words, "text", 16) + 62)
    p = Picture(long, 44, words, 10)
    ink = INK if main else CREAM
    p.add(
        f'<rect x=".75" y=".75" width="{long - 1.5}" height="42.500" rx="9.500" fill="{ORANGE if main else PANEL}" stroke="{ORANGE if main else "#5A4938"}" stroke-width="1.500"/>',
        p.text(words, 18, 27.5, 16, "text", ink),
        f'<path d="M{long - 30} 27l9-9m-7.500 0h7.500v7.500" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    )
    p.save(f"button-{file}.svg")
