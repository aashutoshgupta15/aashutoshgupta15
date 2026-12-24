// The year of contributions: a tower that tips over and becomes the graph.
import { EMPTY, FONT, GOLD, GREEN, esc, n, paint, square, tile } from "./tile.mjs";

const clamp = (x, low = 0, high = 1) => Math.min(Math.max(x, low), high);
const mix = (a, b, t) => a + (b - a) * t;
const ease = (x) => {
  const t = clamp(x);
  return t * t * (3 - 2 * t);
};
const rnd = (x) => {
  const y = Math.sin(x * 127.1 + 3.7) * 43758.5453;
  return y - Math.floor(y);
};
const at = (date) => new Date(`${date}T12:00:00Z`);
const name = (date, how) => date.toLocaleDateString("en", { ...how, timeZone: "UTC" });
const number = (x) => x.toLocaleString("en");
const min = (list) => Math.min(...list);
const max = (list) => Math.max(...list);

/** Nobody waits longer than this for the longest streak to land. */
const LONGEST_SHOW = 9;

const build = (days) => {
  const busy = days.map((d) => d.count).filter(Boolean).sort((a, b) => a - b);
  const mark = (q) => busy[Math.floor(busy.length * q)] ?? 1;
  const [a, b, c] = [mark(0.25), mark(0.5), mark(0.78)];
  const first = at(days[0].date).getUTCDay();
  const streaks = [];
  const cells = days.map(({ count }, i) => {
    const level = !count ? 0 : count <= a ? 1 : count <= b ? 2 : count <= c ? 3 : 4;
    const cell = { i, w: Math.floor((i + first) / 7), d: (i + first) % 7, level, count, streak: -1 };
    if (count) {
      if (!i || !days[i - 1].count) streaks.push([]);
      streaks.at(-1).push(cell);
      cell.streak = streaks.length - 1;
    }
    return cell;
  });
  const longest = streaks.reduce((best, s, i) => (s.length > (streaks[best]?.length ?? 0) ? i : best), 0);
  const weeks = cells.at(-1).w + 1;
  const grid = new Map(cells.map((cell) => [cell.w * 7 + cell.d, cell]));
  const get = (w, d) => (d < 0 || d > 6 ? undefined : grid.get(w * 7 + d));

  // the year is cut into pieces that can be dropped from above
  const taken = new Set();
  const open = (cell) => !!cell?.level && cell.streak !== longest && !taken.has(cell);
  const pieces = [];
  let clock = 0.9;
  for (const seed of cells) {
    if (!open(seed)) continue;
    const piece = [seed];
    taken.add(seed);
    const p = pieces.length;
    const want = [2, 3, 4, 4, 4, 5][Math.floor(rnd(p * 3.1) * 6)];
    while (piece.length < want) {
      const near = piece
        .flatMap(({ w, d }) => [get(w, d + 1), get(w, d - 1), get(w + 1, d)])
        .filter(open)
        .filter((cell) => cell.w <= seed.w + 1 && (cell.w === seed.w || !open(get(cell.w - 1, cell.d))));
      if (!near.length) break;
      const cell = near[Math.floor(rnd(p * 7 + piece.length) * near.length)];
      piece.push(cell);
      taken.add(cell);
    }
    // the first ones take their time, and then it goes faster and faster
    const slow = Math.exp(-p / 13);
    const [ws, ds] = [piece.map((o) => o.w), piece.map((o) => o.d)];
    pieces.push({
      cells: piece,
      start: clock,
      long: 0.3 + slow * 0.62,
      to: [(min(ds) + max(ds)) / 2, (min(ws) + max(ws)) / 2],
      turns: slow > 0.12 ? Math.floor(rnd(p * 5) * 3) - 1 : 0,
      shift: slow > 0.12 ? Math.round((rnd(p * 9) - 0.5) * 5) : 0,
      low: min(ws),
      slow: slow > 0.12,
    });
    clock += 0.085 + slow * 0.52;
  }
  const end = pieces.at(-1);
  const real = (end ? end.start + end.long : 0.5) + 0.35;
  const speed = Math.min(1, (LONGEST_SHOW - 3.2) / real);
  for (const piece of pieces) {
    piece.start *= speed;
    piece.long *= mix(speed, 1, 0.35);
    piece.land = piece.start + piece.long;
  }
  const built = max([0.4, ...pieces.map((p) => p.land)]) + 0.35;
  const months = [];
  days.forEach((day, i) => {
    if (i && day.date.slice(0, 7) !== days[i - 1].date.slice(0, 7))
      months.push({ w: cells[i].w + (cells[i].d ? 1 : 0), name: name(at(day.date), { month: "short" }) });
  });
  const full = Array.from({ length: weeks }, (_, w) => [0, 1, 2, 3, 4, 5, 6].every((d) => get(w, d)?.level));
  return {
    days, cells, get, weeks, pieces, months, full, longest,
    gold: streaks[longest] ?? [],
    times: { built, zoomed: built + 1, down: built + 1.85, drop: built + 2.55, done: built + 3 },
    best: days.reduce((best, day) => (day.count > best.count ? day : best)),
    total: days.reduce((sum, day) => sum + day.count, 0),
  };
};

export const drawGraph = (days, { width: w, height: h }) => {
  const it = build(days);
  const { times, weeks, gold, pieces } = it;
  const wide = w >= 560;
  const HEAD = 56; // the title sits above the scene
  const FOOT = 52;
  const css = [];
  const out = [];

  // ---- the camera follows the top of the tower
  const cams = [];
  for (let i = 0, cam = 0; i <= (times.zoomed + 0.1) * 60; i++) {
    const landed = pieces.filter((p) => p.land <= i / 60);
    const top = max([0, ...landed.slice(-6).map((p) => p.low)]);
    cam += (clamp(top - 3.6, 0, Math.max(weeks - 8, 0)) - cam) * (1 - Math.exp(-6 / 60));
    cams.push(cam);
  }
  const camera = (t) => cams[Math.min(Math.round(t * 60), cams.length - 1)];

  // ---- where the board is: a tower while it is built, a graph once it lies down
  const S = Math.min((h - 40) / 10.6, wide ? 38 : (w - 168) / 7);
  const label = wide ? 34 : 0;
  const f = Math.min((w - (wide ? 40 : 24) - label) / weeks, 17);
  const pose = (t) => {
    const zoom = ease((t - times.built) / (times.zoomed - times.built));
    const tip = clamp((t - times.zoomed) / (times.down - times.zoomed)) ** 2.7;
    const after = t - times.down;
    const bounce = after > 0 && after < 0.86 ? Math.abs(Math.sin(after * 11)) * Math.exp(-after * 6.5) * 0.05 : 0;
    const turn = ((tip - bounce) * Math.PI) / 2;
    const small = Math.min((h - 30) / weeks, S);
    const k = mix(mix(S, small, zoom), f, tip ** 4);
    const floor = h - 14;
    const high = Math.abs(Math.cos(turn)) * (weeks / 2) * k + Math.abs(Math.sin(turn)) * 3.5 * k;
    const stand = mix(w / 2, Math.max(w * 0.13, small * 4 + 12), zoom);
    return { tip, turn, k, cx: mix(stand, (w + label) / 2, tip), cy: floor - high + camera(t) * S * (1 - zoom) };
  };
  const move = (p) =>
    `translate(${n(p.cx)}px,${n(p.cy)}px) rotate(${n((p.turn * 180) / Math.PI)}deg) scale(${n(p.k)})`;
  const rest = pose(99);
  const [mx, my] = [(cell) => cell.d - 3, (cell) => (weeks - 1) / 2 - cell.w]; // on the board
  const screen = (week, day) => [rest.cx + (week - (weeks - 1) / 2) * f, rest.cy + (day - 3) * f];

  const still = times.down + 0.88;
  const steps = [];
  for (let t = 0; t < times.built; t += 0.1) steps.push(t);
  for (let t = times.built; t < still; t += 0.035) steps.push(t);
  css.push(`@keyframes board{${steps.map((t) => `${n((t / still) * 100)}%{transform:${move(pose(t))}}`).join("")}}`);
  const turned = (part) => times.zoomed + (times.down - times.zoomed) * part ** (1 / 2.7);
  const [swapA, swapB] = [turned(0.3), turned(0.9)];

  // Without its animation, everything stands as it does at the end: that is what is
  // shown when motion is reduced.
  css.push(
    `text{font-family:${FONT}}`,
    `#board{transform:${move(rest)};animation:board ${n(still)}s linear backwards}`,
    `@keyframes on{from,to{opacity:1}}@keyframes in{from{opacity:0}}@keyframes out{from{opacity:1}}`,
    `.t,.away,.n,.w,.b,.s,.r{opacity:0}`,
    `.t{animation:on ${n(swapB)}s}`,
    `#lie{animation:in ${n(swapB - swapA)}s ${n(swapA)}s backwards}`,
    `.away{animation:on ${n(times.built)}s,out .5s ${n(times.built)}s}`,
    `.n{animation:on 1s}`,
    `.late{animation:in .4s ${n(times.down + 0.15)}s backwards}`,
    `.end{animation:in .4s ${n(times.done + 0.2)}s backwards}`,
    `.y{animation:y cubic-bezier(.45,0,.85,.5) backwards}@keyframes y{from{transform:translateY(var(--y))}}`,
    `.x{animation:x backwards}@keyframes x{0%,16%{transform:translate(var(--x)) rotate(var(--r))}52%{transform:none}}`,
    `.w{fill:#effff2;animation:w .4s}@keyframes w{from{opacity:.75}}`,
    `.b{transform-box:fill-box;transform-origin:center;animation:b .55s}@keyframes b{from{opacity:1}to{opacity:0;transform:scale(2.4,.3)}}`,
    `.j{animation:j .42s ease-out}@keyframes j{35%{transform:translate(var(--j))}}`,
    `#shake{animation:q .4s ${n(times.down)}s,q .5s ${n(times.done)}s}`,
    `@keyframes q{0%{transform:translateY(7px)}20%{transform:translate(3px,-5px)}40%{transform:translate(-3px,3px)}60%{transform:translate(2px,-2px)}80%{transform:translateY(1px)}}`,
    `#hole{opacity:0;animation:hole .6s ease-in-out infinite alternate}@keyframes hole{from{opacity:.5}to{opacity:1}}`,
    `#holes{opacity:0;animation:on ${n(times.done)}s}`,
  );

  // ---- colours and tiles
  const defs = [
    ...[1, 2, 3, 4].flatMap((l) => [
      paint(`a${l}`, GREEN[l]), tile(`t${l}`, `a${l}`, GREEN[l]), tile(`l${l}`, `a${l}`, GREEN[l], -90),
      paint(`o${l}`, GOLD[l]), tile(`g${l}`, `o${l}`, GOLD[l]),
    ]),
    `<linearGradient id="bg" x2="0" y2="1"><stop stop-color="#0D1117"/><stop offset="1" stop-color="#111922"/></linearGradient>`,
    `<radialGradient id="halo" cx=".5" cy=".72" r=".5"><stop stop-color="#2EA043" stop-opacity=".17"/><stop offset="1" stop-color="#2EA043" stop-opacity="0"/></radialGradient>`,
    `<linearGradient id="line"><stop stop-color="#7DF08E" stop-opacity="0"/><stop offset=".5" stop-color="#A0BED7" stop-opacity=".55"/><stop offset="1" stop-color="#7DF08E" stop-opacity="0"/></linearGradient>`,
    `<linearGradient id="beam"><stop stop-color="#AAFFBE" stop-opacity="0"/><stop offset=".5" stop-color="#AAFFBE"/><stop offset="1" stop-color="#AAFFBE" stop-opacity="0"/></linearGradient>`,
    `<linearGradient id="tail" x2="0" y2="1"><stop stop-color="#7CF08E" stop-opacity="0"/><stop offset="1" stop-color="#7CF08E" stop-opacity=".35"/></linearGradient>`,
    `<linearGradient id="wall"><stop stop-color="#5D6B7A"/><stop offset=".3" stop-color="#C9D6E2"/><stop offset=".5" stop-color="#5D6B7A"/><stop offset="1" stop-color="#252D37"/></linearGradient>`,
    `<clipPath id="card"><rect width="${w}" height="${HEAD + h + FOOT}" rx="16"/></clipPath>`,
    `<clipPath id="ground"><rect width="${w}" height="${h - 13}"/></clipPath>`,
    `<clipPath id="scene"><rect width="${w}" height="${h + FOOT}"/></clipPath>`,
  ];

  const text = (words, x, y, size, weight, color, more = "") =>
    `<text x="${n(x)}" y="${n(y)}" font-size="${size}" font-weight="${weight}" fill="${color}" ${more}>${esc(words)}</text>`;
  const right = `text-anchor="end"`;
  const SOFT = "#AEB9C6";

  // ---- the well
  const half = 3.5 * S;
  out.push(
    `<rect y="${h - 13}" width="${w}" height="1.4" fill="url(#line)"/>`,
    `<g class="away"><rect x="${n(w / 2 - half - 5)}" y="0" width="${n(half * 2 + 10)}" height="${h - 13}" fill="#03060A" opacity=".72"/>`,
    ...[-1, 1].map((side) => `<rect x="${n(w / 2 + side * (half + 9) - 4)}" y="0" width="8" height="${h - 13}" fill="url(#wall)"/>`),
    `</g>`,
  );

  // ---- the board
  const board = [];
  board.push(
    `<path fill="${EMPTY}" stroke="#fff" stroke-opacity=".055" stroke-width=".03" d="${it.cells.map((c) => square(mx(c), my(c), 0.86, 0.17)).join("")}"/>`,
  );
  if (gold.length)
    board.push(
      `<g id="holes"><path id="hole" fill="#FFBE3C" fill-opacity=".2" stroke="#FFD04A" stroke-width=".05" d="${gold.map((c) => square(mx(c), my(c), 0.8, 0.15)).join("")}"/></g>`,
    );
  board.push(`<g class="t">`);
  // names of the months beside the tower
  board.push(
    `<g class="away" fill="#C5CED8" font-size=".46" font-weight="600" text-anchor="end">`,
    ...it.months.map((m) => {
      const y = (weeks - 1) / 2 - m.w + 0.5;
      return `<path d="M-4.300 ${n(y)}h.3" stroke="#7D8B99" stroke-width=".06"/><text x="-4.450" y="${n(y - 0.05)}">${m.name}</text>`;
    }),
    `</g>`,
  );
  for (const piece of pieces) {
    const [px, py] = [piece.to[0] - 3, (weeks - 1) / 2 - piece.to[1]];
    const p = pose(piece.start);
    const fall = -(p.cy / p.k + py + 2.6);
    const time = `animation-duration:${n(piece.long)}s;animation-delay:${n(piece.start)}s`;
    const uses = piece.cells
      .map((c) => `<use href="#t${c.level}" x="${n(mx(c) - px)}" y="${n(my(c) - py)}"/>`)
      .join("");
    const tails = piece.slow
      ? `<g class="n" style="${time}">${[...new Set(piece.cells.map((c) => c.d))]
          .map((d) => {
            const y = min(piece.cells.filter((c) => c.d === d).map(my)) - py;
            return `<rect x="${n(d - 3 - px - 0.42)}" y="${n(y - 3)}" width=".84" height="3" fill="url(#tail)"/>`;
          })
          .join("")}</g>`
      : "";
    const inner =
      piece.shift || piece.turns
        ? `<g class="x" style="--x:${piece.shift}px;--r:${piece.turns * 90}deg;${time}">${uses}</g>`
        : uses;
    board.push(
      `<g transform="translate(${n(px)} ${n(py)})"><g class="y" style="--y:${n(fall)}px;${time}">${piece.shift || piece.turns ? "" : tails}${inner}</g></g>`,
      `<path class="w" style="animation-delay:${n(piece.land)}s" d="${piece.cells.map((c) => square(mx(c), my(c), 0.92, 0.18)).join("")}"/>`,
    );
  }
  // light runs through a full week
  const landing = new Map(pieces.flatMap((p) => p.cells.map((c) => [c, p.land])));
  const lines = [];
  it.full.forEach((is, week) => {
    if (!is) return;
    const when = max([0, 1, 2, 3, 4, 5, 6].map((d) => landing.get(it.get(week, d)) ?? 99));
    if (when > 90) return;
    lines.push(when);
    board.push(
      `<rect class="b" style="animation-delay:${n(when)}s" x="-4" y="${n((weeks - 1) / 2 - week - 0.5)}" width="8" height="1" fill="url(#beam)"/>`,
    );
  });
  board.push(`</g><g id="lie">`);
  // the graph, one group for a week, so that weeks can jump when something heavy lands
  const middle = gold.length ? gold.reduce((sum, c) => sum + c.w, 0) / gold.length : weeks / 2;
  for (let week = 0; week < weeks; week++) {
    const lit = it.cells.filter((c) => c.w === week && c.level && c.streak !== it.longest);
    if (!lit.length) continue;
    const far = Math.abs(week - middle);
    const jump = 1.1 * Math.exp(-far * 0.05);
    board.push(
      `<g class="j" style="--j:${n(-jump)}px;animation-delay:${n(times.done + far * 0.013)}s">${lit
        .map((c) => `<use href="#l${c.level}" x="${n(mx(c))}" y="${n(my(c))}"/>`)
        .join("")}</g>`,
    );
  }
  board.push(`</g>`);
  // what the tower has outgrown sinks into the ground
  out.push(`<g clip-path="url(#ground)"><g id="board">${board.join("")}</g></g>`);

  // ---- names around the finished graph
  out.push(`<g class="late">`);
  let free = -99;
  const small = 13;
  for (const m of it.months) {
    const [x, y] = screen(m.w, 0);
    const left = x - f / 2;
    const long = m.name.length * 7.6;
    if (left < free || left + long > w) continue;
    out.push(text(m.name, left + 1, y - f / 2 - 8, small, 600, SOFT));
    free = left + long + 8;
  }
  if (wide)
    ["Mon", "Wed", "Fri"].forEach((day, i) => {
      const [x, y] = screen(0, 1 + i * 2);
      out.push(text(day, x - f / 2 - 8, y + 4.5, small, 600, SOFT, right));
    });
  out.push(`</g>`);

  // ---- the longest streak comes from close to the eye, and says its number
  if (gold.length) {
    const spots = gold.map((c) => screen(c.w, c.d));
    const [gx, gy] = [0, 1].map((i) => spots.reduce((sum, s) => sum + s[i], 0) / spots.length);
    css.push(
      `#gold{animation:gold ${n(times.done - times.drop)}s ${n(times.drop)}s cubic-bezier(.6,0,.9,.4) backwards}`,
      `@keyframes gold{from{transform:translateY(${n(-gy - f * 9)}px) scale(1.9)}}`,
      `#days{animation:pop .3s ${n(times.done)}s cubic-bezier(.2,.8,.3,1) backwards}@keyframes pop{from{opacity:0;transform:scale(2.4)}}`,
      `#stem{animation:stem .3s ${n(times.done + 0.12)}s backwards;transform-box:fill-box;transform-origin:bottom}@keyframes stem{from{transform:scaleY(0)}}`,
      `.r{animation:r .75s ${n(times.done)}s cubic-bezier(.1,.7,.3,1)}@keyframes r{from{opacity:1;transform:scale(.08)}to{opacity:0}}`,
      `.s{animation:s .8s ${n(times.done)}s}@keyframes s{0%{opacity:1;animation-timing-function:ease-out}45%{opacity:1;transform:translate(var(--x),var(--y));animation-timing-function:ease-in}100%{opacity:0;transform:translate(calc(var(--x)*2),20px)}}`,
    );
    out.push(
      `<g transform="translate(${n(gx)} ${n(gy)})"><g id="gold">${gold
        .map((c, i) => `<use href="#g${c.level}" transform="translate(${n(spots[i][0] - gx)} ${n(spots[i][1] - gy)}) scale(${n(f)})"/>`)
        .join("")}</g>`,
      `<ellipse class="r" rx="${n(w * 0.42)}" ry="${n(h * 0.42)}" fill="none" stroke="#FFE082" stroke-width="4"/>`,
      ...Array.from({ length: 34 }, (_, i) => {
        const s = n(2 + rnd(i * 3) * 3);
        return `<rect class="s" style="--x:${n((rnd(i) - 0.5) * 210)}px;--y:${n(-20 - rnd(i * 7) * 110)}px" width="${s}" height="${s}" fill="${["#FFD04A", "#FFF3B8", "#FFFFFF", "#57F287"][i % 4]}"/>`;
      }),
      `</g>`,
    );
    const size = wide ? 60 : 46;
    const words = `${number(gold.length)} day${gold.length > 1 ? "s" : ""}`;
    const top = screen(0, 0)[1] - f / 2;
    const base = top - (wide ? 62 : 52);
    const long = Math.max(words.length * size * 0.56, 110);
    const x = clamp(gx, long / 2 + 20, w - long / 2 - 20);
    out.push(
      `<path id="stem" d="M${n(gx)} ${n(top - 25)}V${n(base + 12)}" stroke="#FFD04A" stroke-width="2"/>`,
      `<g transform="translate(${n(x)} ${n(base)})"><g id="days" text-anchor="middle">`,
      text("Longest streak", 0, -size * 0.86, 15, 600, "#F4E6BE"),
      text(words, 0, 0, size, 800, "#FFD04A", `letter-spacing="-1"`),
      `</g></g>`,
    );
  }

  // ---- what stands beside the tower while it is built
  const side = [];
  const count = (values, x, y, size, more) => {
    values.forEach(([from, value], i) => {
      const long = (values[i + 1]?.[0] ?? times.built + 0.5) - from;
      if (long > 0)
        side.push(text(number(value), x, y, size, 800, "#FFFFFF", `class="n" style="animation-delay:${n(from)}s;animation-duration:${n(long)}s" ${more}`));
    });
  };
  const beside = w / 2 + half + 28;
  side.push(text(wide ? "Full weeks" : "Weeks", beside, 40, 14, 600, SOFT));
  count([[0, 0], ...lines.sort((a, b) => a - b).map((t, i) => [t, i + 1])], beside, 78, 34, "");
  if (gold.length)
    side.push(
      text(wide ? "Longest streak" : "Streak", beside, 126, 14, 600, SOFT),
      text(wide ? "Lands last" : "Last", beside, 148, 16, 700, "#FFD04A"),
    );
  if (wide) {
    let sum = 0;
    const sums = [[0, 0]];
    for (const piece of [...pieces].sort((a, b) => a.land - b.land)) {
      sum += piece.cells.reduce((s, c) => s + c.count, 0);
      if (piece.land - sums.at(-1)[0] < 0.07) sums.at(-1)[1] = sum;
      else sums.push([piece.land, sum]);
    }
    side.push(text("Contributions", w / 2 - half - 92, 40, 14, 600, SOFT, right));
    count(sums, w / 2 - half - 92, 82, 42, right);
  }

  // ---- the words above and below
  const facts = [
    ["Full weeks ", number(it.full.filter(Boolean).length), ""],
    ["Busiest day ", number(it.best.count), ` on ${name(at(it.best.date), { month: "short", day: "numeric" })}`],
  ];
  const foot = `<text class="end" x="20" y="${h + 30}" font-size="15" fill="#C5CED8">${facts
    .map(([a, b, c], i) => `<tspan${i ? ' dx="28"' : ""}>${a}</tspan><tspan font-weight="700" fill="#fff">${b}</tspan><tspan>${c}</tspan>`)
    .join("")}</text>`;
  const H = HEAD + h + FOOT;
  const title = `${number(it.total)} contribution${it.total === 1 ? "" : "s"} in the last year`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${title}">
<style>${css.join("\n")}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>
<defs>${defs.join("")}</defs>
<g clip-path="url(#card)"><rect width="${w}" height="${H}" fill="url(#bg)"/><rect width="${w}" height="${H}" fill="url(#halo)"/>
${text(title, 20, 36, 18, 700, "#FFFFFF")}
<g transform="translate(0 ${HEAD})"><g clip-path="url(#scene)"><g id="shake">${out.join("\n")}</g><g class="away">${side.join("")}</g>${foot}</g></g></g>
</svg>
`;
};
