// Render a built video to out/<name>.mp4 (SHIPSHOW_OUT moves out/), the name taken from its path (lib.mjs outName).
//   node bin/render.mjs videos/<name> [--draft]
// and masters its audio to video.json "loudness" (LUFS; -14 by default, YouTube's; false for none).
import { mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { HF, die, loudnessTarget, masterLoudness, outDir, outName, pageProblem, renderEnv, run, videoDir, recordStep } from "./lib.mjs";

const dir = videoDir(process.argv[2]);
const stale = pageProblem(dir);
if (stale) die(stale);
const draft = process.argv.includes("--draft");
// A Blender scene in the page may still be a quick draft (D121): a full render never ships one.
const rough = (JSON.parse(readFileSync(join(dir, "meta.json"), "utf8")).blender ?? []).filter((b) => b.quality !== "final");
if (rough.length && !draft) die(`the page holds draft Blender scenes (${rough.map((b) => b.scene).join(", ")}): node bin/build.mjs ${process.argv[2]} --final first, or render with --draft`);
mkdirSync(outDir(), { recursive: true });
const out = join(outDir(), `${outName(dir)}${draft ? "-draft" : ""}.mp4`);
const t0 = Date.now();
await run(HF, ["render", dir, "-o", out, "--fps", "30", "--quality", draft ? "draft" : "high", "--quiet"], { stdio: ["ignore", "inherit", "inherit"], env: renderEnv() })
  .catch((e) => die(e.message));
// Master the audio to the loudness the video is played at (video.json "loudness", default -14 LUFS; false turns it off).
const target = loudnessTarget(dir);
if (target !== null) {
  const m = masterLoudness(out, target);
  if (!m) console.log(`audio already at ${target} LUFS`);
  else console.log(`audio mastered from ${m.before} to ${m.after} LUFS (${m.gain >= 0 ? "+" : ""}${m.gain.toFixed(1)} dB, peaks limited by up to ${m.limited.toFixed(1)} dB)${m.after < target - 0.5 ? `; held under ${target} so no peak loses more than 3 dB` : ""}`);
}
console.log(`${out} in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
let video = null;
try { video = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")).total; } catch { /* timing is optional here */ }
recordStep(dir, draft ? "render-draft" : "render", t0, { video });
