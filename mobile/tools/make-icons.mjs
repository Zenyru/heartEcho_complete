// Draws every icon from the one logo in logo.mjs. Run: npm run icons  (needs Playwright's Chromium)
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { mark, svg } from "./logo.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");
const at = (p) => new URL("../" + p, import.meta.url).pathname;

const BG = `<defs><radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#23114a"/><stop offset=".55" stop-color="#0f0722"/><stop offset="1" stop-color="#050309"/></radialGradient></defs>`;
// k = how much of the picture the heart fills
const icon = (k, { bg = true, radius = 0, mono = false } = {}) =>
  svg(`${BG}${bg ? `<rect x="-50" y="-50" width="100" height="100" rx="${radius}" fill="url(#bg)"/>` : ""}<g transform="scale(${k / 108})">${mark({ mono })}</g>`, "-50 -50 100 100");

writeFileSync(at("public/logo.svg"), svg(mark()));
const jobs = [
  ["public/icon-180.png", 180, icon(56)],
  ["public/icon-192.png", 192, icon(56, { radius: 22 })],
  ["public/icon-512.png", 512, icon(56, { radius: 22 })],
  ["public/icon-maskable.png", 512, icon(48)],
];
const res = "android/app/src/main/res/";
if (existsSync(at(res))) {
  for (const [d, k] of [["mdpi", 1], ["hdpi", 1.5], ["xhdpi", 2], ["xxhdpi", 3], ["xxxhdpi", 4]]) {
    mkdirSync(at(`${res}mipmap-${d}`), { recursive: true });
    jobs.push([`${res}mipmap-${d}/ic_launcher.png`, 48 * k, icon(58, { radius: 22 })]);
    jobs.push([`${res}mipmap-${d}/ic_launcher_round.png`, 48 * k, icon(52, { radius: 50 })]);
    jobs.push([`${res}mipmap-${d}/ic_launcher_foreground.png`, 108 * k, icon(40, { bg: false })]);
    jobs.push([`${res}mipmap-${d}/ic_launcher_background.png`, 108 * k, svg(`${BG}<rect x="-50" y="-50" width="100" height="100" fill="url(#bg)"/>`, "-50 -50 100 100")]);
    jobs.push([`${res}mipmap-${d}/ic_launcher_monochrome.png`, 108 * k, icon(40, { bg: false, mono: true })]);
  }
}
const browser = await chromium.launch();
const page = await browser.newPage();
for (const [file, size, picture] of jobs) {
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>body{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${picture}`);
  await page.screenshot({ path: at(file), omitBackground: true });
}
await browser.close();
console.log(jobs.length + 1, "icons made");
