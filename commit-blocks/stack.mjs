// What Aashutosh works with, as blocks that fall into full lines. Change the lists here.
import { FONT, GOLD, GREEN, esc, n, paint } from "./tile.mjs";

const DARK = "#04140A";
const GROUPS = [
  { name: "Design", colors: GOLD[4], ink: "#2B1B00", items: ["UX research", "User flows", "Interface design", "Prototyping", "Design systems"] },
  { name: "Build", colors: GREEN[4], ink: DARK, items: ["React", "Next.js", "TypeScript", "Node.js", "Python", "FastAPI", "PostgreSQL", "Redis", "Docker", "C++"] },
  { name: "Brand", colors: GREEN[3], ink: DARK, items: ["Logo and merch", "Copywriting", "Content strategy", "Social media"] },
  { name: "Tools", colors: GREEN[1], ink: "#FFFFFF", items: ["Figma", "FigJam", "Miro", "Photoshop", "Illustrator", "Procreate"] },
];

export const drawStack = (w) => {
  const wide = w >= 560;
  const [left, edge, high, size] = wide ? [104, 16, 46, 16] : [14, 14, 44, 16];
  const room = w - left - edge;
  const need = (word) => word.length * size * 0.56 + 26;

  // every line is filled from side to side
  const lines = [];
  GROUPS.forEach((group, g) => {
    const total = group.items.reduce((sum, item) => sum + need(item), 0);
    const rows = Math.ceil(total / room);
    let row = [];
    const sum = (list) => list.reduce((s, item) => s + need(item), 0);
    const all = [];
    for (const item of group.items) {
      if (row.length && (sum(row) + need(item) > room || (sum(row) + need(item) / 2 > total / rows && all.length < rows - 1))) {
        all.push(row);
        row = [];
      }
      row.push(item);
    }
    all.push(row);
    all.forEach((items, i) => {
      const spare = (room - sum(items)) / items.length;
      let x = left;
      lines.push({
        g, name: i ? "" : group.name,
        blocks: items.map((item) => {
          const block = { item, x, w: need(item) + spare };
          x += block.w;
          return block;
        }),
      });
    });
  });

  let y = 16;
  for (const line of lines) {
    if (!wide && line.name) y += 26;
    line.y = y;
    y += high;
    if (!wide && lines[lines.indexOf(line) + 1]?.name) y += 8;
  }
  const h = y + 16;

  // the lowest line is filled first, and Design lands last, in gold
  let clock = 0.5;
  const out = [];
  for (const line of [...lines].reverse()) {
    const { colors, ink } = GROUPS[line.g];
    const [hi, , lo] = colors;
    if (line.name)
      out.push(
        wide
          ? `<text x="20" y="${n(line.y + high / 2 + 5.5)}" fill="#C5CED8" font-size="16" font-weight="600">${line.name}</text>`
          : `<text x="16" y="${n(line.y - 9)}" fill="#C5CED8" font-size="15" font-weight="600">${line.name}</text>`,
      );
    const order = line.blocks.map((_, i) => i).sort((a, b) => ((a * 7 + line.g) % 5) - ((b * 7 + line.g) % 5));
    for (const i of order) {
      const { item, x, w: long } = line.blocks[i];
      const [bx, bw] = [x + 2, long - 4];
      out.push(
        `<g class="y" style="--y:${n(-line.y - high - 10)}px;animation-delay:${n(clock)}s">` +
          `<rect x="${n(bx)}" y="${line.y + 2}" width="${n(bw)}" height="${high - 4}" rx="9" fill="${lo}"/>` +
          `<rect x="${n(bx)}" y="${line.y + 2}" width="${n(bw)}" height="${high - 8}" rx="9" fill="url(#c${line.g}f)"/>` +
          `<path d="M${n(bx + 1.5)} ${line.y + 12}q0-8.500 8.500-8.500h${n(bw - 20)}q8.500 0 8.500 8.500" fill="none" stroke="${hi}" stroke-width="1.500" opacity=".75"/>` +
          `<text x="${n(x + long / 2)}" y="${n(line.y + high / 2 + 3.5)}" text-anchor="middle" fill="${ink}" font-size="${size}" font-weight="600">${esc(item)}</text></g>`,
      );
      clock += 0.13;
    }
    out.push(
      `<rect class="b" style="animation-delay:${n(clock + 0.33)}s" x="${left}" y="${line.y + 2}" width="${room}" height="${high - 4}" rx="9" fill="#EFFFF2"/>`,
    );
    clock += 0.12;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="What I work with">
<style>text{font-family:${FONT}}
.y{animation:y .45s cubic-bezier(.45,0,.85,.5) backwards}@keyframes y{from{transform:translateY(var(--y))}}
.b{opacity:0;animation:b .5s}@keyframes b{from{opacity:.8}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>
<defs>${GROUPS.map((group, g) => paint(`c${g}`, group.colors)).join("")}<clipPath id="card"><rect width="${w}" height="${h}" rx="16"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="${w}" height="${h}" fill="#0D1117"/>
${out.join("\n")}
</g>
</svg>
`;
};
