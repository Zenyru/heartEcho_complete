import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

// The app shares its maths (zones, calm score, message parser…) and its music with the website,
// so both always behave the same. That's what "@site" is: the website's src folder.
export default defineConfig({
  base: "./", // works from any folder (the Android app, GitHub Pages, …)
  plugins: [react()],
  resolve: { alias: { "@site": fileURLToPath(new URL("../src", import.meta.url)) } },
  server: { fs: { allow: [".."] } },
  build: { target: "es2020", assetsInlineLimit: 0, chunkSizeWarningLimit: 900 },
});
