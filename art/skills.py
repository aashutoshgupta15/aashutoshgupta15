"""The skills. A route keeps picking one of each, because a product needs all four."""
from kit import *

SKILLS = {
    "Product": ["Product strategy", "User research", "Journey mapping", "Competitor scans", "PRDs", "Prioritisation", "Success metrics", "A/B test plans", "Usability testing"],
    "Design": ["Information architecture", "Wireframes", "Interface design", "Interaction design", "Prototypes", "Design systems", "Logo and merch", "Illustration", "Creative direction"],
    "Build": ["Full-stack apps", "API design", "Microservices", "Event-driven systems", "Concurrency", "Real-time apps", "Database design", "Algorithms in C++", "Data and ML"],
    "Grow": ["Content strategy", "Copywriting", "Social media", "Brand building", "Lead generation", "Outreach", "Sponsorship pitches", "Consumer psychology", "Growth experiments"],
}
ROUTES = [(1, 2, 0, 1), (4, 5, 2, 8), (6, 4, 5, 4), (0, 8, 7, 3), (8, 0, 1, 7), (3, 6, 8, 0)]
STEP = 2.2


def skills(file, w, wide):
    m = 24 if wide else 16
    line = 34 if wide else 31
    size = 15.5 if wide else 14
    head = 92 if wide else 66
    per = 4 if wide else 2
    block = head + 9 * line
    cw = (w - 2 * m + 14) / per if wide else (w - 2 * m + 8) / per
    h = block + 14 if wide else 2 * block + 22
    p = Picture(w, int(h), "Skills. " + ". ".join(f"{a}: {', '.join(b)}" for a, b in SKILLS.items()))
    dots(p)
    spots, names = [], list(SKILLS)
    for c, name in enumerate(names):
        x, y = m + (c % per) * cw, (c // per) * (block + 8)
        p.add(p.text(name, x + 7, y + (58 if wide else 46), 46 if wide else 38, "serif", ORANGE))
        p.add(f'<path d="M{n(x + 8)} {y + head - 16}H{n(x + cw - 22)}" stroke="#5A4938"/>')
        spots.append([])
        for i, skill in enumerate(SKILLS[name]):
            sy = y + head + i * line
            p.add(p.text(skill, x + 8, sy + line / 2 + 3, size, "text", CREAM))
            spots[-1].append((x, sy - 2, width(skill, "text", size) + 16, line - 4))
    whole = STEP * len(ROUTES)
    share = 100 / len(ROUTES)
    p.css.append(
        f".r{{opacity:0;animation:r {n(whole)}s infinite}}"
        f"@keyframes r{{0%{{opacity:0}}{n(share * 0.1)}%,{n(share * 0.92)}%{{opacity:1}}{n(share)}%,100%{{opacity:0}}}}"
        f".w{{stroke-dasharray:1;stroke-dashoffset:0;animation:w {n(whole)}s infinite}}"
        f"@keyframes w{{0%{{stroke-dashoffset:1}}{n(share * 0.45)}%,100%{{stroke-dashoffset:0}}}}"
    )
    for r, route in enumerate(ROUTES):
        t = f"animation-delay:{n(r * STEP + 0.6)}s"
        # the first route is what stays when motion is reduced
        p.add(f'<g class="r" style="{t}{";opacity:1" if r == 0 else ""}">')
        for c, i in enumerate(route):
            x, y, long, high = spots[c][i]
            if wide and c < 3:
                nx, ny, _, nh = spots[c + 1][route[c + 1]]
                a, b, e, f = x + long, y + high / 2, nx, ny + nh / 2
                bend = max(16, (e - a) / 2)
                p.add(f'<path class="w" style="{t}" d="M{n(a)} {n(b)}C{n(a + bend)} {n(b)} {n(e - bend)} {n(f)} {n(e)} {n(f)}" pathLength="1" fill="none" stroke="{ORANGE}" stroke-width="2"/>')
        for c, i in enumerate(route):
            x, y, long, high = spots[c][i]
            p.add(
                f'<rect x="{n(x)}" y="{n(y)}" width="{n(long)}" height="{high}" rx="7" fill="{ORANGE}"/>',
                p.text(SKILLS[names[c]][i], x + 8, y + 2 + line / 2 + 3, size, "text", INK),
            )
        p.add("</g>")
    p.save(file)


skills("skills.svg", 820, True)
skills("skills-small.svg", 400, False)
