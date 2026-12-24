"""The card of the current work, and the buttons."""
from kit import *


def card(file, title, lines, foot, draw):
    for w, wide in (820, True), (400, False):
        side(f"{file}{'' if wide else '-small'}.svg", w, title, lines, foot, draw, wide)


def side(file, w, title, lines, foot, draw, wide):
    h = 220 if wide else 316
    p = Picture(w, h, f"{title}. {' '.join(lines)}")
    dots(p)
    m, x0, y0 = (28, 0, 0) if wide else (18, 0, 168)
    p.add(p.text(title, m, y0 + (66 if wide else 34), 46 if wide else 42, "serif", CREAM))
    size, step = (16.5, 23.5) if wide else (16.5, 23)
    p.add(*(p.text(line, m, y0 + (100 if wide else 62) + i * step, size, "text", SOFT) for i, line in enumerate(lines)))
    p.add(p.text(foot, m, h - (24 if wide else 18), 13, "mono", ORANGE))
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


card(
    "oddpixels", "Oddpixels",
    ["Animated UI components for React and HTML.", "I design and code each one. Open source,", "one file each, ready to copy or install."],
    "aashutoshgupta15/odd.pixels",
    oddpixels,
)

# ---- the buttons
for file, words, main in [("portfolio", "Portfolio", True), ("linkedin", "LinkedIn", False), ("oddpixels", "Oddpixels", False)]:
    long = math.ceil(width(words, "text", 16) + 62)
    p = Picture(long, 44, words, 10)
    ink = INK if main else CREAM
    p.add(
        f'<rect x=".75" y=".75" width="{long - 1.5}" height="42.500" rx="9.500" fill="{ORANGE if main else PANEL}" stroke="{ORANGE if main else "#5A4938"}" stroke-width="1.500"/>',
        p.text(words, 18, 27.5, 16, "text", ink),
        f'<path d="M{long - 30} 27l9-9m-7.500 0h7.500v7.500" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    )
    p.save(f"button-{file}.svg")
