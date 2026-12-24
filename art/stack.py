"""The tech stack, as the layers of one product. A request goes all the way down and back."""
from kit import *

LAYERS = [
    ("Design", "Figma  FigJam  Miro  Canva", "Photoshop  Illustrator  Procreate"),
    ("Interface", "React  Next.js  TypeScript  JavaScript", "Tailwind  Vite  three.js"),
    ("Services", "Node.js  Express  FastAPI  Python  C++", "Rust  WebSockets  Docker"),
    ("Data", "PostgreSQL  MySQL  MongoDB  Redis", "Prisma  SQLAlchemy  Pinecone"),
    ("Insight", "Pandas  NumPy  SciPy  Scikit-Learn", "Plotly  Streamlit  Gemini"),
]


def art(p, i, k):
    """The top of each layer, drawn flat on 100 by 100 and tilted later. The front is the corner at 100, 100."""
    line = f'fill="none" stroke="{ORANGE}" stroke-width="{n(1.5 / k)}"'
    faint = f'fill="none" stroke="{DIM}" stroke-width="{n(1 / k)}"'
    if i == 4:
        bars = [(18, 14), (30, 22), (42, 20), (54, 36), (66, 46), (78, 66)]
        return (
            f'<path d="M10 90H92M10 90V10" {faint}/>'
            + "".join(f'<rect x="{x - 4}" y="{88 - v}" width="9" height="{v}" fill="{ORANGE if x == 78 else CREAM}"/>' for x, v in bars)
            + f'<path d="M14 66L40 54L56 40L84 12M84 12h-13M84 12v13" {line}/>'
        )
    if i == 0:
        knob = lambda x, y: f'<rect x="{x - 2.5}" y="{y - 2.5}" width="5" height="5" fill="{INK}" stroke="{ORANGE}" stroke-width="{n(1.5 / k)}"/>'
        return (
            f'<rect x="10" y="10" width="80" height="80" {faint} stroke-dasharray="3 3"/>'
            f'<circle cx="34" cy="36" r="15" fill="{ORANGE}"/><path d="M58 22h22v22h-22z" fill="{CREAM}"/>'
            f'<path d="M16 60L16 92M84 82L84 50" {faint}/>'
            f'<path id="curve" d="M16 82C16 50 84 100 84 62" {line}/>{knob(16, 82)}{knob(84, 62)}'
            f'<circle cx="16" cy="58" r="2.500" fill="{ORANGE}"/><circle cx="84" cy="90" r="2.500" fill="{ORANGE}"/>'
        )
    if i == 1:
        return (
            f'<rect x="8" y="8" width="84" height="84" rx="4" fill="{INK}" stroke="{DIM}" stroke-width="{n(1 / k)}"/>'
            f'<path d="M8 20H92M32 20V92" {faint}/>'
            + "".join(f'<circle cx="{14 + c * 5}" cy="14" r="1.500" fill="{SOFT}"/>' for c in range(3))
            + "".join(f'<rect x="13" y="{y}" width="{14 - y % 5}" height="3" rx="1.500" fill="{DIM}"/>' for y in (28, 36, 44, 52))
            + f'<rect x="38" y="27" width="48" height="26" rx="3" fill="{CREAM}"/><rect x="38" y="59" width="22" height="27" rx="3" fill="{LINE}"/>'
            f'<rect x="64" y="59" width="22" height="13" rx="3" fill="{LINE}"/><rect class="press" x="64" y="76" width="22" height="10" rx="3" fill="{ORANGE}"/>'
        )
    if i == 2:
        spots = [(50, 22), (22, 52), (50, 52), (78, 52), (36, 82), (68, 82)]
        wires = [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 5)]
        d = "".join(f"M{spots[a][0]} {spots[a][1]}L{spots[b][0]} {spots[b][1]}" for a, b in wires)
        return (
            f'<path d="{d}" {faint}/><path class="run" d="{d}" {line} stroke-dasharray="4 30"/>'
            + "".join(f'<rect x="{x - 8}" y="{y - 8}" width="16" height="16" rx="4" fill="{CREAM if j else ORANGE}"/>' for j, (x, y) in enumerate(spots))
        )
    cells = []
    for y in range(6):
        for x in range(6):
            r = noise(y * 6 + x + 40)
            fill = ORANGE if r > 0.86 else CREAM if r > 0.62 else LINE
            extra = f' class="bit" style="animation-delay:{n(r * 9 % 3)}s"' if fill != LINE else ""
            cells.append(f'<rect x="{10 + x * 13.6:.1f}" y="{10 + y * 13.6:.1f}" width="12" height="12" rx="2" fill="{fill}"{extra}/>')
    return "".join(cells)


def stack(file, w, wide):
    side, gap, top, cx = (168, 106, 106, 194) if wide else (100, 122, 76, 100)
    k = side / 100
    thick = 11 if wide else 8
    half = side * 0.866
    last = len(LAYERS) - 1
    h = top + gap * last + side / 2 + thick + (34 if wide else 30)
    h = math.ceil(h)
    p = Picture(w, h, "Tech stack. " + ". ".join(f"{name}: {', '.join((one + '  ' + two).split('  '))}" for name, one, two in LAYERS))
    dots(p)
    p.css.append(
        ".up{animation:up 1s cubic-bezier(.2,.9,.2,1) .35s backwards}@keyframes up{from{transform:translateY(var(--y))}}"
        ".bob{animation:bob 5s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-5px)}}"
        ".name{animation:name .5s cubic-bezier(.2,.8,.2,1) backwards}@keyframes name{from{opacity:0;transform:translateX(-14px)}}"
        ".run{animation:run 1.600s linear infinite}@keyframes run{to{stroke-dashoffset:-34}}"
        ".bit{animation:bit 3s step-end infinite}@keyframes bit{40%{opacity:.3}55%{opacity:1}}"
        ".press{animation:press 4s infinite}@keyframes press{0%,86%,100%{opacity:1}92%{opacity:.4}}"
        ".ring{opacity:0;animation:ring 4s infinite}@keyframes ring{0%{opacity:1}16%,100%{opacity:0}}"
        f".fall{{animation:fall 4s 1.400s cubic-bezier(.45,0,.55,1) infinite}}@keyframes fall{{0%,6%{{transform:none}}48%,54%{{transform:translateY({gap * last}px)}}96%,100%{{transform:none}}}}"
    )
    # drawn from below, so that the design lies on top
    for i in range(last, -1, -1):
        name, *rows = LAYERS[i]
        cy = top + i * gap
        delay = f"animation-delay:{n(-i * 0.7)}s"
        iso = f"matrix(.866 .5 -.866 .5 {cx} {n(cy - side / 2)}) scale({k})"
        left, right, front = cx - half, cx + half, cy + side / 2
        p.add(
            f'<g class="up" style="--y:{n((last / 2 - i) * (gap - 16))}px"><g class="bob" style="{delay}">',
            f'<path d="M{n(left)} {cy}L{cx} {n(front)}L{n(right)} {cy}v{thick}L{cx} {n(front + thick)}L{n(left)} {cy + thick}z" fill="{INK}" stroke="{LINE}" stroke-width="1.200" stroke-linejoin="round"/>',
            f'<g transform="{iso}"><rect width="100" height="100" fill="{PANEL}" stroke="#5A4938" stroke-width="{n(1.2 / k)}"/>{art(p, i, k)}'
            f'<rect class="ring" style="animation-delay:{n(1.4 + 4 * (0.06 + 0.42 * [0, 0.33, 0.5, 0.67, 1][i]))}s" width="100" height="100" fill="{ORANGE}" fill-opacity=".25" stroke="{ORANGE}" stroke-width="{n(2.5 / k)}"/></g>',
            "</g></g>",
        )
        # the leader and the words
        t = 0.75 + i * 0.12
        tx = 408 if wide else 208
        color = ORANGE if i == 0 else CREAM
        p.add(f'<g class="name" style="animation-delay:{n(t)}s">')
        if wide:
            p.add(
                f'<path d="M{n(right + 10)} {cy}H{tx - 14}" stroke="{DIM}" stroke-dasharray="2 5"/>',
                p.text(name, tx, cy + 1, 40, "serif", color),
                *(p.text(row, tx, cy + 24 + j * 20, 14, "mono", SOFT if j == 0 else DIM) for j, row in enumerate(rows)),
            )
        else:
            words = "  ".join(rows).split("  ")
            lines = [""]
            for word in words:
                more = f"{lines[-1]}  {word}" if lines[-1] else word
                if width(more, "mono", 12) > w - tx - 8:
                    lines.append(word)
                else:
                    lines[-1] = more
            y = cy - 4 - (len(lines) - 2) * 8
            p.add(p.text(name, tx, y, 31, "serif", color))
            p.add(*(p.text(row, tx, y + 18 + j * 17, 12, "mono", SOFT) for j, row in enumerate(lines)))
        p.add("</g>")
    # the request itself, along the left edge of every layer
    x = cx - half
    p.add(
        f'<path d="M{n(x)} {top}V{top + gap * last}" stroke="{ORANGE}" stroke-opacity=".5" stroke-dasharray="2 5" style="animation:name .4s 1s backwards"/>',
        f'<g style="animation:name .3s 1.200s backwards"><g class="fall"><rect x="{n(x - 6)}" y="{top - 6}" width="12" height="12" rx="3" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/></g></g>',
    )
    p.save(file)


stack("stack.svg", 820, True)
stack("stack-small.svg", 400, False)
