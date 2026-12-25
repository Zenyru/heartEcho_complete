// The HeartEcho mark: the left half is a solid heart, the right half is its echo,
// the same heart rippling outwards like sound waves. Everything is made from ONE heart shape.
// heart outline around (0,0), about 100 wide
const HEART = "M0 44 C-30 22 -50 3 -50 -18 C-50 -35 -38 -46 -24 -46 C-13 -46 -4 -40 0 -31 C4 -40 13 -46 24 -46 C38 -46 50 -35 50 -18 C50 3 30 22 0 44 Z";
// the heart, made smaller around its middle (real numbers, so the gradient stays in place)
const scaled = (k) => {
  let i = 0;
  return HEART.replace(/-?\d+(\.\d+)?/g, (n) => (i++ % 2 === 0 ? n * k : n * k - (1 - k) * 5).toFixed(2));
};
export const STOPS = `<stop offset="0" stop-color="#ff2de1"/><stop offset=".5" stop-color="#822dff"/><stop offset="1" stop-color="#3cd2ff"/>`;

export function mark({ mono = false } = {}) {
  const paint = mono ? "#fff" : "url(#he-g)";
  // echoes: the same heart at three sizes. The smallest is solid, the others are outlines.
  const echoes = [
    [0.3, 0, 1],
    [0.655, 9.5, 1],
    [1.0, 8, 0.95],
  ]
    .map(([s, w, o]) => {
      const d = scaled(s);
      return w === 0
        ? `<path d="${d}" fill="${paint}"/>`
        : `<path d="${d}" fill="none" stroke="${paint}" stroke-width="${w}" stroke-linejoin="round" opacity="${mono ? 1 : o}"/>`;
    })
    .join("");
  return `<defs><linearGradient id="he-g" gradientUnits="userSpaceOnUse" x1="-46" y1="-46" x2="54" y2="30">${STOPS}</linearGradient>
<clipPath id="he-l"><rect x="-70" y="-70" width="67.5" height="140"/></clipPath><clipPath id="he-r"><rect x="3.5" y="-70" width="70" height="140"/></clipPath></defs>
<g clip-path="url(#he-l)"><path d="${HEART}" fill="${paint}" stroke="${paint}" stroke-width="8" stroke-linejoin="round"/></g>
<g clip-path="url(#he-r)">${echoes}</g>`;
}
export const svg = (inner, box = "-64 -62 128 124", extra = "") => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box}" ${extra}>${inner}</svg>`;
