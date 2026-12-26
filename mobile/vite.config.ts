import { defineConfig, type Plugin } from "vite";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

// Tells the offline helper (src/sw.js) which files belong to this build
const offline = (): Plugin => ({
  name: "offline",
  apply: "build",
  enforce: "post",
  generateBundle(_, bundle) {
    const names = Object.keys(bundle).filter((f) => f !== "index.html");
    const songs = readdirSync("../public/music").map((f) => f.replace(".mp3", ""));
    const isMusic = (f: string) => f.endsWith(".mp3") && songs.some((s) => f.startsWith(`assets/${s}-`));
    const app = ["./", ...readdirSync("public"), ...names.filter((f) => !isMusic(f))];
    const code = readFileSync("src/sw.js", "utf8").replace("self.__APP__", JSON.stringify(app)).replace("self.__MUSIC__", JSON.stringify(names.filter(isMusic)));
    // the page can change without any file name changing, so its fingerprint goes in too
    const page = createHash("sha256").update(readFileSync("index.html")).digest("hex").slice(0, 12);
    this.emitFile({ type: "asset", fileName: "sw.js", source: `// ${page}\n${code}` });
  },
});

// The app shares its maths (zones, calm score, message parser…) and its music with the website,
// so both always behave the same. That's what "@site" is: the website's src folder.
export default defineConfig({
  base: "./", // works from any folder (the Android app, GitHub Pages, …)
  plugins: [react(), offline()],
  resolve: { alias: { "@site": fileURLToPath(new URL("../src", import.meta.url)) } },
  server: { fs: { allow: [".."] } },
  build: { target: "es2020", assetsInlineLimit: 0, chunkSizeWarningLimit: 900 },
});
