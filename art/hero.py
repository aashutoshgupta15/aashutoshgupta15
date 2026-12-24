"""The opening: a request runs through the backend, comes out as a name in blocks,
and a designer's cursor puts the last letter in its place."""
from kit import *

LETTERS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
}
WORD, ODD = "AASHUTOSH", 6
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
FRAMES = 12


def flames(p, high, px):
    """Pixel fire along the bottom. It loops, so every wave comes back to where it began."""
    cols, rows = math.ceil(p.w / px), math.ceil(high / px)
    turn = math.tau / FRAMES
    waves = [(noise(i) * 6.28, 0.05 + noise(i + 9) * 0.33, 1 + i % 2, 0.6 + noise(i + 20) * 0.6) for i in range(9)]
    colors = [EMBER, DEEP, ORANGE, "#FFC98A"]
    for f in range(FRAMES):
        paths = [[] for _ in colors]
        for x in range(cols):
            v = sum(a * math.sin(x * k + ph + f * turn * s * (1 if i % 2 else -1)) for i, (ph, k, s, a) in enumerate(waves))
            top = rows * (0.46 + 0.1 * v + 0.12 * noise(x * 3 + f * 57))
            for y in range(rows):
                heat = 1 - y / max(top, 1)
                grain = (BAYER[(y + f) % 4][x % 4] + 0.5) / 16
                if heat * 1.7 < grain:
                    continue
                level = min(3, int(max(0, (1 - heat) * 2.7 + grain * 0.9 - 0.35)))
                if y < 2 and level == 0 and grain > 0.7:
                    level = 1
                paths[level].append((x, rows - 1 - y))
        d = "".join(
            f'<path stroke="{c}" d="{"".join(f"M{x} {y}h1" for x, y in cells)}"/>' for c, cells in zip(colors, paths) if cells
        )
        p.add(
            f'<g class="f" style="animation-delay:{n(f * 0.11 - FRAMES * 0.11)}s{"" if f == 0 else ";opacity:0"}" '
            f'transform="translate(0 {n(p.h - rows * px)}) scale({px})"><g transform="translate(0 .5)">{d}</g></g>'
        )
    part = 100 / FRAMES
    p.css.append(
        f".f{{animation:f {n(FRAMES * 0.11)}s step-end infinite}}@keyframes f{{0%{{opacity:1}}{n(part)}%,100%{{opacity:0}}}}"
    )


def tile(p, name, hi, mid, lo):
    p.defs.append(
        f'<linearGradient id="{name}f" x2="0" y2="1"><stop stop-color="{hi}"/><stop offset=".45" stop-color="{mid}"/></linearGradient>'
        f'<g id="{name}"><rect x="-.45" y="-.45" width=".9" height=".9" rx=".16" fill="{lo}"/>'
        f'<rect x="-.45" y="-.45" width=".9" height=".79" rx=".16" fill="url(#{name}f)"/></g>'
    )


def hero(file, w, h, wide):
    p = Picture(w, h, "Aashutosh Gupta. I design, build and grow products.")
    dots(p)
    m = 24 if wide else 16

    # ---- the request, and the backend it runs through
    y0 = 32
    ask = "GET /aashutosh"
    p.add(p.text(ask, m, y0 + 4.5, 14, "mono", CREAM))
    cell = width("0", "mono", 14)
    p.add(f'<rect id="type" x="{m}" y="{y0 - 14}" width="{n(cell * len(ask) + 3)}" height="28" fill="{INK}" opacity="0"/>')
    p.css.append(
        f"#type{{animation:type .7s steps({len(ask)}) .2s backwards}}"
        f"@keyframes type{{from{{opacity:1;transform:none}}to{{opacity:1;transform:translateX({n(cell * len(ask))}px)}}}}"
        "@keyframes in{from{opacity:0}}@keyframes blink{50%{opacity:0}}"
    )
    done = "200 OK"
    end = w - m - width(done, "mono", 14)
    p.add(f'<g style="animation:in .15s 2.3s backwards">{p.text(done, end, y0 + 4.5, 14, "mono", ORANGE)}</g>')
    wy = y0 if wide else y0 + 38
    a, b = (m + cell * len(ask) + 16, end - 14) if wide else (m, w - m)
    p.add(f'<path d="M{n(a)} {wy}H{n(b)}" stroke="{LINE}" stroke-width="1.500"/>')
    stops = ["route", "cache", "query", "render"]
    for i, stop in enumerate(stops):
        long = width(stop, "mono", 13) + 22
        x = a + (b - a) * (i + 0.5) / len(stops)
        t = 0.95 + 1.3 * (x - a) / (b - a)
        p.add(
            f'<rect x="{n(x - long / 2)}" y="{wy - 13}" width="{n(long)}" height="26" rx="6" fill="{PANEL}" stroke="{LINE}"/>',
            f'<rect class="hit" style="animation-delay:{n(t)}s,{n(t + 6.65)}s" x="{n(x - long / 2)}" y="{wy - 13}" width="{n(long)}" height="26" rx="6" fill="{ORANGE}" fill-opacity=".22" stroke="{ORANGE}" opacity="0"/>',
            p.text(stop, x, wy + 4.5, 13, "mono", SOFT, "middle"),
        )
    # the packet goes under the first time for this picture, and then keeps coming
    p.add(f'<rect class="packet" x="{n(a - 4)}" y="{wy - 4}" width="8" height="8" rx="2" fill="{ORANGE}" opacity="0"/>')
    p.css.append(
        f".packet{{animation:go 1.3s .95s linear,go8 8s 7.6s linear infinite}}"
        f"@keyframes go{{from{{opacity:1}}to{{opacity:1;transform:translateX({n(b - a)}px)}}}}"
        f"@keyframes go8{{0%{{opacity:1}}16.25%{{opacity:1;transform:translateX({n(b - a)}px)}}16.300%,100%{{opacity:0;transform:translateX({n(b - a)}px)}}}}"
        ".hit{animation:hit .5s,hit8 8s infinite}@keyframes hit{from{opacity:1}}@keyframes hit8{0%{opacity:1}6%,100%{opacity:0}}"
    )

    # ---- the sentence: each verb is set the way it works
    big = 82 if wide else 52
    y1 = 150 if wide else 154
    say = 4.55
    tight = -big * 0.035
    p.css.append(".say{animation:say .5s cubic-bezier(.2,.8,.2,1) backwards}@keyframes say{from{opacity:0;transform:translateY(18px)}}")

    def group(t, *parts):
        p.add(f'<g class="say" style="animation-delay:{n(say + t)}s">', *parts, "</g>")

    def word(words, x, y, t):
        group(t, p.text(words, x, y, big, "sans", spacing=tight))
        return x + width(words, "sans", big, tight)

    def design(x, y, t):
        size = big * 1.3
        long = width("design", "serif", size, -size * 0.01)
        group(t, p.text("design", x + 8, y, size, "serif", ORANGE, spacing=-size * 0.01))
        fx, fy, fw, fh = x, y - size * 0.76, long + 18, size * 1.03
        handles = "".join(
            f'<rect x="{n(hx - 4)}" y="{n(hy - 4)}" width="8" height="8" fill="{INK}" stroke="{ORANGE}" stroke-width="1.500"/>'
            for hx in (fx, fx + fw) for hy in (fy, fy + fh)
        )
        p.add(f'<g style="animation:in .2s 6.35s backwards"><rect x="{n(fx)}" y="{n(fy)}" width="{n(fw)}" height="{n(fh)}" fill="none" stroke="{ORANGE}" stroke-width="1.500"/>{handles}</g>')
        return x + fw + 6, (fx, fy, fw, fh)

    def build(x, y, t):
        size = big * 0.9
        long = width("build", "mono", size, -size * 0.04)
        group(
            t,
            f'<rect x="{n(x)}" y="{n(y - size * 0.86)}" width="{n(long + size * 0.5 + 16)}" height="{n(size * 1.12)}" rx="8" fill="{PANEL}" stroke="{LINE}"/>',
            p.text("build", x + 8, y, size, "mono", CREAM, spacing=-size * 0.04),
            f'<rect x="{n(x + long + 11)}" y="{n(y - size * 0.68)}" width="{n(size * 0.4)}" height="{n(size * 0.78)}" fill="{ORANGE}" style="animation:blink 1.1s step-end infinite"/>',
        )
        return x + long + size * 0.5 + 16

    def grow(x, y, t):
        parts, tops = [], []
        for letter, part in zip("grow", (0.76, 0.88, 1.02, 1.18)):
            size = big * part
            parts.append(p.text(letter, x, y, size, "sans", CREAM))
            long = width(letter, "sans", size, -size * 0.03)
            tops.append((x + long / 2, y - size * 0.53 - big * 0.2))
            x += long
        d = "M" + "L".join(f"{n(a)} {n(b)}" for a, b in tops)
        (a, b), r = tops[-1], big * 0.17
        group(
            t, *parts,
            f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="{n(big * 0.055)}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" style="animation:draw .7s {n(say + t + 0.35)}s ease-out backwards"/>',
            f'<path d="M{n(a - r * 1.15)} {n(b - r * 0.2)}L{n(a)} {n(b)}L{n(a - r * 0.35)} {n(b + r * 1.05)}" fill="none" stroke="{ORANGE}" stroke-width="{n(big * 0.055)}" stroke-linecap="round" stroke-linejoin="round" style="animation:in .2s {n(say + t + 0.95)}s backwards"/>',
        )
        return x
    p.css.append("@keyframes draw{from{stroke-dashoffset:1}}")

    space = big * 0.22
    x = word("I", m, y1, 0) + space
    x, (fx, fy, fw, fh) = design(x, y1, 0.12)
    x = word(",", x - 2, y1, 0.12) + space
    if wide:
        build(x, y1, 0.24)
        y2 = y1 + 116
        x = word("and", m, y2, 0.36) + space
        x = grow(x, y2, 0.48) + space
        word("products.", x, y2, 0.6)
    else:
        y2, y3 = y1 + 76, y1 + 160
        word("and", build(m, y2, 0.24) + space, y2, 0.36)
        x = grow(m, y3, 0.48) + space * 0.8
        word("products.", x, y3, 0.6)

    # ---- fire, and the name that stands in it
    flames(p, 150 if wide else 120, 5 if wide else 4)
    k = (w - 2 * m) / 53
    nx, ny = m + k / 2, h - 7 * k - (30 if wide else 26) + k / 2
    tile(p, "c", "#FFFFFF", "#FFF0DC", "#A88F73")
    tile(p, "o", "#FFB067", "#FF7A1A", "#8F3505")
    # a dark bed keeps the letters clear of the fire
    out = [f'<g transform="translate({n(nx)} {n(ny)}) scale({n(k)})">']
    bed = "".join(f"M{c * 6 + x - 0.62:.2f} {y - 0.62:.2f}h1.240v1.240h-1.240z" for c, l in enumerate(WORD) if c != ODD for y, row in enumerate(LETTERS[l]) for x, on in enumerate(row) if on == "#")
    out.append(f'<path d="{bed}" fill="{INK}" opacity=".8" style="animation:in .3s 4s backwards"/>')
    for c, letter in enumerate(WORD):
        if c == ODD:
            continue
        for x in range(5):
            # what stands together in a column falls together
            y = 6
            while y >= 0:
                if LETTERS[letter][y][x] != "#":
                    y -= 1
                    continue
                piece = []
                while y >= 0 and LETTERS[letter][y][x] == "#" and len(piece) < 4:
                    piece.append(y)
                    y -= 1
                t = 2.3 + noise(c * 5 + x + piece[0] * 31) * 0.95 + (6 - piece[0]) * 0.07
                out.append(
                    f'<g class="d" style="animation-delay:{n(t)}s">'
                    + "".join(f'<use href="#c" x="{c * 6 + x}" y="{r}"/>' for r in piece)
                    + "</g>"
                )
    p.css.append(
        f".d{{animation:d .5s cubic-bezier(.5,0,.9,.6) backwards}}@keyframes d{{from{{transform:translateY({n(-h / k)}px)}}82%{{transform:none;animation-timing-function:ease-out}}90%{{transform:translateY(-.35px)}}}}"
    )
    # the odd one lands crooked, and is put right by hand
    ox = ODD * 6
    slot = "".join(f"M{ox + x - 0.4:.1f} {y - 0.4:.1f}h.8v.8h-.8z" for y, row in enumerate(LETTERS["O"]) for x, on in enumerate(row) if on == "#")
    out.append(f'<path d="{slot}" fill="{INK}" fill-opacity=".8" stroke="{ORANGE}" stroke-width=".1" opacity="0" style="animation:slot 5.500s"/>')
    p.css.append("@keyframes slot{0%,62%{opacity:0}66%,99%{opacity:.8}}")
    # smart guides
    guide = f"M-2 -.5H55M-2 6.500H55"
    out.append(f'<path d="{guide}" stroke="{ORANGE}" stroke-width=".09" stroke-dasharray=".5 .4" opacity="0" style="animation:guide .75s 5.100s"/>')
    p.css.append("@keyframes guide{0%,70%{opacity:1}}")
    dxo, dyo = (3.2, -5.2) if wide else (2.5, -9)
    out.append(
        f'<g transform="translate({ox + 2} 3)"><g id="odd">'
        + "".join(f'<rect x="{x - 2.62:.2f}" y="{y - 3.62:.2f}" width="1.240" height="1.240" fill="{INK}" opacity=".8"/>' for y, row in enumerate(LETTERS["O"]) for x, on in enumerate(row) if on == "#")
        + "".join(f'<use href="#o" x="{x - 2}" y="{y - 3}"/>' for y, row in enumerate(LETTERS["O"]) for x, on in enumerate(row) if on == "#")
        + "</g></g></g>"
    )
    p.css.append(
        "#odd{animation:odd 3.200s 2.300s cubic-bezier(.4,0,.2,1) backwards}"
        f"@keyframes odd{{0%{{transform:translate({dxo}px,{n(-h / k)}px) rotate(-60deg)}}"
        f"30%,72%{{transform:translate({dxo}px,{dyo}px) rotate(14deg)}}94%,100%{{transform:none}}}}"
    )
    p.add(*out)

    # ---- the hand
    hx, hy = nx + (ox + 3.7) * k, ny + 4.2 * k
    cx, cy = fx + fw + 2, fy + fh + 2
    rx, ry = (w - 158, y1 - 34) if wide else (fx + fw + 34, fy + fh * 0.3)
    you = "Aashutosh"
    p.add(f'<g transform="translate({n(rx)} {n(ry)})"><g id="hand">{pointer(p, you)}</g></g>')
    q = lambda x, y: f"transform:translate({n(x - rx)}px,{n(y - ry)}px)"
    p.css.append(
        "#hand{animation:hand 4s 3.500s cubic-bezier(.4,0,.2,1) backwards}"
        f"@keyframes hand{{0%{{{q(w + 60, h * 0.55)}}}22%,28%{{{q(hx + dxo * k, hy + dyo * k)}}}"
        f"45%,52%{{{q(hx, hy)}}}72%,80%{{{q(cx, cy)}}}100%{{transform:none}}}}"
    )
    p.save(file)


hero("hero.svg", 820, 500, True)
hero("hero-small.svg", 400, 500, False)
