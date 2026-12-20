import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
const [, , outDir, ...frames] = process.argv;
const serveUrl = await bundle({ entryPoint: "/home/user/Hola/src/index.ts" });
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const composition = await selectComposition({ serveUrl, id: "HiddenEconomy-EP01-Full", browserExecutable });
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: Number(f), output: `${outDir}/f${String(f).padStart(6, "0")}.jpg`, imageFormat: "jpeg", jpegQuality: 80, scale: 0.5, browserExecutable });
  console.log(f, Date.now() - t0, "ms");
}
