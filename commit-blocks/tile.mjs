// Commit blocks, from Oddpixels, as an SVG that GitHub can play inside a README.
// Copyright (c) 2026 Aashutosh Gupta. MIT License: https://opensource.org/license/mit
// https://oddpixels.vercel.app/components/commit-blocks

export const FONT = `-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif`;
export const EMPTY = "#1B232D";
/** Light, middle and dark of each level. */
export const GREEN = [
  null,
  ["#1E7A44", "#0F5A2E", "#07371B"],
  ["#2FA257", "#167F3E", "#0A5027"],
  ["#55D572", "#2BAE4D", "#127435"],
  ["#B4FFBE", "#56E070", "#1FA045"],
];
export const GOLD = [
  null,
  ["#D79A3A", "#B0721A", "#6E410A"],
  ["#EDB44A", "#CE8C22", "#85530E"],
  ["#FFD166", "#EFAC2E", "#A56912"],
  ["#FFF3B8", "#FFD04A", "#CC8A16"],
];

export const n = (x) => String(+x.toFixed(3)).replace(/^(-?)0\./, "$1.");
export const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

/** The two gradients of a colour: its face, and the shallow dish in it. */
export const paint = (id, [hi, mid, lo]) =>
  `<linearGradient id="${id}f" x2="0" y2="1"><stop stop-color="${hi}"/><stop offset=".3" stop-color="${mid}"/></linearGradient>` +
  `<linearGradient id="${id}d" x2="0" y2="1"><stop stop-color="${lo}"/><stop offset=".5" stop-color="${mid}"/><stop offset="1" stop-color="${hi}"/></linearGradient>`;

/** One tile, 1 by 1 around its middle. `turn` keeps the light on top when the board lies down. */
export const tile = (id, colors, [hi, , lo], turn = 0) =>
  `<g id="${id}" transform="${turn ? `rotate(${turn}) ` : ""}scale(.02083) translate(-24 -24)">` +
  `<rect x="2.6" y="2.6" width="42.8" height="42.8" rx="9" fill="${lo}"/>` +
  `<rect x="2.6" y="2.6" width="42.800" height="38" rx="9" fill="url(#${colors}f)"/>` +
  `<rect x="10" y="9" width="28" height="25" rx="6" fill="url(#${colors}d)" opacity=".55"/>` +
  `<path d="M4 14Q4 4 13 3.600H35Q44 4 44 14" fill="none" stroke="${hi}" stroke-width="1.600" opacity=".75"/>` +
  `<ellipse cx="11" cy="8.200" rx="3.600" ry="1.700" fill="#fff" opacity=".9"/></g>`;

/** A rounded square of size `s` around x, y, as a part of a path. */
export const square = (x, y, s, r) => {
  const l = n(s - 2 * r);
  const a = (dx, dy) => `a${n(r)} ${n(r)} 0 0 1 ${n(dx)} ${n(dy)}`;
  return `M${n(x - s / 2 + r)} ${n(y - s / 2)}h${l}${a(r, r)}v${l}${a(-r, r)}h-${l}${a(-r, -r)}v-${l}${a(r, -r)}z`;
};
