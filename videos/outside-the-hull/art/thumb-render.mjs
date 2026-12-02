// Preview the thumbnails before `npm run package` exists for this video: renders thumbnail.html, thumbnail-b.html and
// thumbnail-c.html exactly as package does (headless Chrome, 1280 by 720), then each at 320 by 180 (the size most viewers
// see) and one sheet of the three side by side at 320 px.
//   node videos/outside-the-hull/art/thumb-render.mjs <out-folder>
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { existsSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { chromePath } from "../../../bin/shot.mjs";
import puppeteer from "puppeteer-core";

const dir = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = process.argv[2];
if (!out) { console.error("usage: node thumb-render.mjs <out-folder>"); process.exit(1); }
mkdirSync(out, { recursive: true });

const pages = ["thumbnail.html", "thumbnail-b.html", "thumbnail-c.html"].filter((p) => existsSync(join(dir, p)));
const browser = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: ["--hide-scrollbars", "--allow-file-access-from-files"] });
const small = [];
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 });
  for (const p of pages) {
    await page.goto(pathToFileURL(join(dir, p)).href, { waitUntil: "networkidle0" });
    await page.evaluate(() => document.fonts.ready);
    const full = join(out, p.replace(/\.html$/, ".png"));
    await page.screenshot({ path: full, clip: { x: 0, y: 0, width: 1280, height: 720 } });
    const s = full.replace(/\.png$/, "-320.png");
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", full, "-vf", "scale=320:180:flags=area", s]);
    small.push(s);
    console.log(full);
  }
} finally {
  await browser.close();
}
if (small.length > 1) {
  const sheet = join(out, "sheet-320.png");
  const inputs = small.flatMap((s) => ["-i", s]);
  const pads = small.map((_, i) => `[${i}]pad=332:192:6:6:white[p${i}]`).join(";");
  const stack = small.map((_, i) => `[p${i}]`).join("") + `hstack=inputs=${small.length}`;
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", ...inputs, "-filter_complex", `${pads};${stack}`, sheet]);
  console.log(sheet);
}
