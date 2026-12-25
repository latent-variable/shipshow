// A scene drawn in Blender, cut into the video like any other piece (DESIGN D121). Optional: a video without one never
// looks for Blender.
//   node bin/blender.mjs videos/<name> [scene] [--at 1.5,4] [--final]   stills of each Blender scene, to look at
//   node bin/blender.mjs videos/<name> [scene] --clip [--final]         its clip, before a build asks for it
// In scenes.html:  <figure class="ss-blender" data-blender="blender/lock.py" data-beats="key: key; turn: turns#2"></figure>
// The script (Python, beside the video) is text and is committed; what it draws is kept in ~/.cache/shipshow/blender/,
// named by everything that decides the picture, so a build draws only what changed. A beat is a spoken word, as in
// data-cue. An element around a label with data-pin="<name>" follows shot.pin("<name>", ...) across the screen.
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { closeSync, copyFileSync, existsSync, mkdirSync, mkdtempSync, openSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync, writeSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { basename, dirname, join, relative, resolve } from "node:path";
import { REPO, config, die, flag, recordStep, round, themeCss, videoDir } from "./lib.mjs";
import { cueTime } from "./cue.mjs";
import { cssTokens, resolveMoods } from "./moods.mjs";
import { isEntry } from "./entry.mjs";
import { htmlAttr as attr } from "./html.mjs";
import { cueOf, videoHtml } from "./meme.mjs";

const KIT = join(REPO, "kit", "blender");
export const FPS = 30;
export const MIN_BLENDER = 5;
/** What each quality costs and shows. A draft is a quarter of the pixels at half the frames, for judging movement. */
export const QUALITY = {
  draft: { width: 960, height: 540, step: 2, samples: 16 },
  final: { width: 1920, height: 1080, step: 1, samples: 0 },   // 0: the script's own SAMPLES
};
const TOKENS = ["bg", "ink", "muted", "accent", "accent-2", "accent-3", "card", "line", "good", "bad"];

export const blenderCache = () => process.env.SHIPSHOW_BLENDER_CACHE || join(homedir(), ".cache", "shipshow", "blender");
const un = (s) => s.replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
const sha = (x) => createHash("sha256").update(x).digest("hex");

let found;
/** {path, version} of the Blender to use (SHIPSHOW_BLENDER, the Mac app, or PATH), or {why} when there is none that will do. */
export function findBlender() {
  if (found) return found;
  const named = process.env.SHIPSHOW_BLENDER;
  const tries = named ? [named] : ["/Applications/Blender.app/Contents/MacOS/Blender", "blender"];
  let old = null;
  for (const path of tries) {
    const r = spawnSync(path, ["--version"], { encoding: "utf8" });
    const version = r.status === 0 ? r.stdout.match(/Blender (\d+\.\d+(?:\.\d+)?)/)?.[1] : null;
    if (version && parseInt(version) >= MIN_BLENDER) return (found = { path, version });
    if (version) old = version;
  }
  return (found = { why: old ? `Blender ${old} is too old: ${MIN_BLENDER}.0 or newer is needed (https://www.blender.org/download/)`
    : named ? `SHIPSHOW_BLENDER is ${named}, which is not a Blender that runs`
    : "Blender is not installed (https://www.blender.org/download/, or set SHIPSHOW_BLENDER to its program)" });
}

/** "open: look; turn: turns#2" as [["open", "look"], ["turn", "turns#2"]]. */
export function parseBeats(text = "") {
  const out = text.split(";").map((x) => x.trim()).filter(Boolean).map((x) => {
    const m = x.match(/^([\w-]+)\s*:\s*(\S+)$/);
    if (!m) throw new Error(`data-beats has "${x}": a beat is "name: word", and beats are separated by ";"`);
    return [m[1], m[2]];
  });
  const twice = out.find(([n], i) => out.findIndex(([k]) => k === n) !== i);
  if (twice) throw new Error(`data-beats names "${twice[0]}" twice`);
  return out;
}

/** #rgb, #rrggbb or rgb() as three numbers from 0 to 1; null for anything else (a gradient, a var). */
export function rgb(value = "") {
  const v = value.trim(), h = v.match(/^#([\da-f]{3}|[\da-f]{6})$/i)?.[1];
  if (h) return (h.length === 3 ? [...h].map((c) => c + c) : h.match(/../g)).map((c) => parseInt(c, 16) / 255);
  const m = v.match(/^rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)/);
  return m ? m.slice(1, 4).map((n) => +n / 255) : null;
}

/** The theme's colours a scene may ask for, from its tokens ({"--accent": "#..."}), following one var(). */
export function themeColors(tokens) {
  const read = (v) => rgb(v) ?? rgb(tokens[v?.match(/^var\((--[\w-]+)/)?.[1]] ?? "");
  return Object.fromEntries(TOKENS.map((t) => [t, read(tokens[`--${t}`])]).filter(([, c]) => c));
}

/** Everything a script reads: itself, the modules beside it that it imports, and each shot.file("..."). Throws on a missing one. */
export function scriptInputs(script) {
  const files = {}, py = new Set();
  const read = (f) => {
    if (py.has(f)) return;
    py.add(f);
    const src = readFileSync(f, "utf8");
    for (const m of src.matchAll(/^\s*(?:from\s+(\w+)\s+import|import\s+(\w+))/gm)) {
      const mod = join(dirname(script), `${m[1] ?? m[2]}.py`);
      if (existsSync(mod)) read(mod);
    }
    for (const m of src.matchAll(/\.file\(\s*["']([^"']+)["']/g)) {
      const path = resolve(dirname(script), m[1]);
      if (!existsSync(path)) throw new Error(`${basename(f)} reads ${m[1]}, which is not there`);
      files[m[1]] = path;
    }
  };
  read(script);
  return { py: [...py].sort(), files };
}

/** The files whose change makes a built page out of date (build.mjs records their hashes for `package`). */
export const blenderInputs = (script) => { const { py, files } = scriptInputs(script); return [...py, ...Object.values(files)]; };

/** The name of a drawing: a hash of all that decides the picture. The voice moving a beat by a hundredth is a new drawing. */
export function sceneKey({ script, length, beats, colors, quality }, version) {
  const { py, files } = scriptInputs(script);
  const kit = readdirSync(KIT).filter((f) => f.endsWith(".py")).sort().map((f) => join(KIT, f));
  const bytes = [...kit, ...py, ...Object.values(files).sort()].map((f) => sha(readFileSync(f)));
  return sha(JSON.stringify(["blender1", bytes, length, beats, colors, quality, QUALITY[quality], FPS, version])).slice(0, 20);
}

const alive = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; } };

/** One drawing at a time on this machine: the graphics are shared with everything else on it. Waits its turn. */
async function turn(work) {
  const lock = join(blenderCache(), "turn");
  mkdirSync(blenderCache(), { recursive: true });
  for (let told = false; ;) {
    try {
      const fd = openSync(lock, "wx");
      writeSync(fd, String(process.pid));
      closeSync(fd);
      break;
    } catch (e) {
      if (e.code !== "EEXIST") throw e;
      const pid = +readFileSync(lock, "utf8") || 0;
      // Its owner is gone (or finished: it leaves "0"): take it by a rename, which only one waiter can win.
      if ((pid === 0 && Date.now() - statSync(lock).mtimeMs > 1000) || (pid && !alive(pid))) {
        try { renameSync(lock, join(blenderCache(), "turn-last")); } catch { /* another waiter took it */ }
        continue;
      }
      if (!told && pid) console.log(`waiting for another Blender drawing on this machine (process ${pid})`);
      told ||= Boolean(pid);
      await new Promise((r) => setTimeout(r, 500));
    }
  }
  try { return await work(); } finally {
    try { if (readFileSync(lock, "utf8") === String(process.pid)) renameSync(lock, join(blenderCache(), "turn-last")); } catch { /* already given up */ }
  }
}

/** Run Blender headless on a job and give back its last report. Throws with what the script said when it fails. */
function draw(job, where) {
  const blender = findBlender();
  if (blender.why) throw new Error(blender.why);
  const file = join(mkdtempSync(join(tmpdir(), "ss-blender-")), "job.json");
  writeFileSync(file, JSON.stringify(job));
  return turn(() => new Promise((ok, no) => {
    // --factory-startup: none of the person's add-ons load, a live server among them. --offline-mode: no network.
    const p = spawn(blender.path, ["-b", "--factory-startup", "--offline-mode", "--python-exit-code", "3", "--python", join(KIT, "run.py"), "--", file], { stdio: ["ignore", "pipe", "pipe"] });
    let report = null, log = "", rest = "";
    const read = (d) => {
      const lines = (rest + d).split("\n");
      rest = lines.pop();
      for (const l of lines) {
        if (!l.startsWith("SS {")) { if (!/^(Fra:|Saved:|Time:|\s*$|\d\d:\d\d)/.test(l)) log = (log + l + "\n").slice(-6000); continue; }
        const x = JSON.parse(l.slice(3));
        if (x.done) report = x;
        else if (x.piece && (x.piece % 5 === 0 || x.piece === x.of)) console.log(`  ${where}: ${x.piece} of ${x.of} s drawn, ${x.seconds} s so far`);
      }
    };
    p.stdout.on("data", read);
    p.stderr.on("data", read);
    p.on("error", no);
    p.on("close", (code) => (code === 0 && report ? ok(report) : no(new Error(`Blender stopped (${code}):\n${log.trim().split("\n").slice(-14).join("\n")}`))));
  }));
}

const jobFor = (scene, extra) => ({ script: scene.script, length: scene.length, fps: FPS, beats: scene.beats, colors: scene.colors, quality: scene.quality,
  files: scriptInputs(scene.script).files, ...QUALITY[scene.quality], stills: null, ...extra });

/** What the cache holds for a scene, or null: {file, info}. */
function kept(key) {
  const file = join(blenderCache(), `${key}.mp4`), info = join(blenderCache(), `${key}.json`);
  return existsSync(file) && existsSync(info) ? { file, info: JSON.parse(readFileSync(info, "utf8")) } : null;
}

/** The clip of a scene at its quality, drawn if nothing kept matches. A stopped drawing goes on from its last whole second. */
export async function clip(scene, where) {
  const blender = findBlender();
  if (blender.why) throw new Error(blender.why);
  const key = sceneKey(scene, blender.version), have = kept(key);
  if (have) return have;
  const pieces = join(blenderCache(), "pieces", key);
  mkdirSync(pieces, { recursive: true });
  console.log(`${where}: drawing ${scene.length} s in Blender (${scene.quality})`);
  const report = await draw(jobFor(scene, { pieces }), where);
  const n = Math.ceil(report.frames / FPS);
  writeFileSync(join(pieces, "list.txt"), Array.from({ length: n }, (_, i) => `file '${String(i).padStart(4, "0")}.mp4'`).join("\n") + "\n");
  const file = join(blenderCache(), `${key}.mp4`), tmp = join(blenderCache(), `${key}.${process.pid}.part.mp4`);
  // The pieces are close to lossless; this is the one lossy step before HyperFrames. A keyframe a second, so a seek is exact.
  const r = spawnSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", join(pieces, "list.txt"), "-an", "-vf", `fps=${FPS},tpad=stop_mode=clone:stop_duration=1,format=yuv420p`,
    "-t", String(report.frames / FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-g", String(FPS), "-keyint_min", String(FPS), "-movflags", "+faststart", tmp], { encoding: "utf8" });
  if (r.status !== 0) throw new Error(`ffmpeg could not join the pieces: ${r.stderr || r.error?.message}`);
  renameSync(tmp, file);
  const { pins, ...cost } = report;
  const info = { ...cost, quality: scene.quality, length: scene.length, pins };
  writeFileSync(join(blenderCache(), `${key}.json`), JSON.stringify(info));
  console.log(`${where}: ${report.drawn} frames in ${report.draw} s (${round(report.draw / scene.length)} s per second of video), ${report.memory} GB`);
  return { file, info };
}

/** A pin's path as "frame,x,y,seen ..." with a point only where the straight line between its neighbours is off by a pixel. */
export function pinPath(track) {
  const keepAt = new Set([0, track.length - 1]);
  const split = (a, b) => {
    let worst = 1, at = -1;
    for (let i = a + 1; i < b; i++) {
      const k = (i - a) / (b - a);
      const off = track[i][2] !== track[a][2] ? 1e6 - Math.abs(i - a) : Math.hypot(track[i][0] - track[a][0] - k * (track[b][0] - track[a][0]), track[i][1] - track[a][1] - k * (track[b][1] - track[a][1]));
      if (off > worst) { worst = off; at = i; }
    }
    if (at > 0) { keepAt.add(at); split(a, at); split(at, b); }
  };
  split(0, track.length - 1);
  return [...keepAt].sort((a, b) => a - b).map((i) => [i, ...track[i]].join(",")).join(" ");
}

/** Every Blender figure of the page: [{sceneId, whole, attrs, scene, begins, window}], its beats turned into seconds. */
export function figures(src, dir, { byId, cueTime, tokensAt, quality }) {
  const out = [];
  for (const s of src.matchAll(/<section([^>]*)>([\s\S]*?)<\/section>/g)) {
    const id = attr(s[1], "data-scene"), timed = byId[id];
    for (const m of s[2].matchAll(/<figure([^>]*\bdata-blender="([^"]*)"[^>]*)>[\s\S]*?<\/figure>/g)) {
      const name = un(m[2]), where = `scene ${id}: data-blender="${name}"`;
      const script = resolve(dir, name);
      if (!existsSync(script) || !script.endsWith(".py")) die(`${where}: no such script (a Python file in the video's folder, usually blender/<shot>.py)`);
      if (!timed) die(`${where}: no script/${id}.txt for this scene`);
      const cue = cueOf(s[2], m.index, m[1]), begins = cue === undefined ? timed.start : cueTime(timed, cue, where);
      const window = round(timed.start + timed.duration - 0.01 - begins);
      if (!(window > 0)) die(`${where}: its cue must be before the scene ends`);
      try {
        const beats = Object.fromEntries(parseBeats(un(attr(m[1], "data-beats") ?? "")).map(([k, c]) => {
          const at = round(cueTime(timed, c, `${where}, beat "${k}"`) - begins);
          if (at < 0) throw new Error(`beat "${k}" comes before the figure does`);
          return [k, at];
        }));
        out.push({ id, whole: m[0], attrs: m[1], name, where, begins, window, sceneStart: timed.start,
          scene: { script, length: Math.ceil(window * FPS) / FPS, beats, colors: themeColors(tokensAt(timed.start)), quality } });
      } catch (e) { die(`${where}: ${e.message}`); }
    }
  }
  return out;
}

/** The page's HTML with each Blender figure filled: its clip (drawn when nothing kept matches), or a card when a draft is
 *  built without Blender; and each data-pin given its path. `last: "<scene>"` figures (data-blender-last) show that scene's
 *  last frame, still. */
export async function blenderScenes(src, dir, ctx) {
  if (!/\bdata-blender(?:-last)?="/.test(src)) return { src, used: [] };
  const final = ctx.quality === "final", used = [], byScene = {};
  let html = src;
  for (const f of figures(src, dir, ctx)) {
    let got;
    const blender = findBlender();
    if (blender.why) {
      if (final) die(`${f.where}: ${blender.why}`);
      console.warn(`${f.where}: ${blender.why}; a card stands in for it, and a final render will refuse`);
    } else {
      try {
        // A draft page shows the final drawing when there is one: it is already made.
        const best = final ? null : kept(sceneKey({ ...f.scene, quality: "final" }, blender.version));
        got = best ?? await clip(f.scene, f.where);
      } catch (e) { die(`${f.where}: ${e.message}`); }
    }
    let inner = `<div class="ss-blender-missing">3D scene, not drawn: ${basename(f.name)}</div>`, more = "";
    if (got) {
      const rel = join("assets", "blender", basename(got.file)), to = join(dir, rel);
      mkdirSync(dirname(to), { recursive: true });
      if (!existsSync(to) || statSync(to).size !== statSync(got.file).size) copyFileSync(got.file, to);
      inner = videoHtml(rel, f.begins, f.window, "blender");
      const i = got.info;
      more = ` data-blender-quality="${i.quality}" data-blender-engine="${i.engine} ${i.samples}" data-blender-start="${round(f.begins - f.sceneStart)}" data-blender-length="${f.scene.length}"`
        + ` data-blender-beats="${Object.entries(f.scene.beats).map(([k, t]) => `${k} ${round(f.begins + t)}`).join("; ")}" data-blender-cost="${i.draw} s, ${i.memory} GB"`;
    }
    used.push({ ...f, quality: got?.info.quality ?? "none" });
    byScene[f.id] = { ...f, got, file: got ? join(dir, "assets", "blender", basename(got.file)) : null };
    html = html.replace(f.whole, () => `<figure${f.attrs}${more}>${inner}</figure>`);
  }
  // A still of another scene's end, so a place the viewer has seen can come back under new labels.
  html = html.replace(/<figure([^>]*\bdata-blender-last="([^"]*)"[^>]*)>[\s\S]*?<\/figure>/g, (_, attrs, id) => {
    const from = byScene[id];
    if (!from) die(`data-blender-last="${id}": that scene has no data-blender figure`);
    if (!from.file) return `<figure${attrs}><div class="ss-blender-missing">3D scene, not drawn: the end of ${id}</div></figure>`;
    const png = from.file.replace(/\.mp4$/, "-last.png");
    if (!existsSync(png)) {
      const r = spawnSync("ffmpeg", ["-v", "error", "-y", "-sseof", "-0.5", "-i", from.file, "-update", "1", `${png}.part.png`], { encoding: "utf8" });
      if (r.status !== 0) die(`data-blender-last="${id}": ${r.stderr}`);
      renameSync(`${png}.part.png`, png);
    }
    return `<figure${attrs} data-blender-quality="${from.got.info.quality}"><img class="ss-blender-img" src="${relative(dir, png)}" alt=""></figure>`;
  });
  // Pins: in the shot's own scene, and in a scene that shows its last frame.
  html = html.replace(/<section([^>]*)>([\s\S]*?)<\/section>/g, (whole, attrs, body) => {
    if (!/\bdata-pin="/.test(body)) return whole;
    const id = attr(attrs, "data-scene"), last = attr(body.match(/<figure[^>]*\bdata-blender-last="[^"]*"[^>]*>/)?.[0] ?? "", "data-blender-last");
    const from = byScene[last ?? id];
    if (!from) die(`scene ${id} has a data-pin but no Blender figure to follow`);
    return `<section${attrs}>${body.replace(/\bdata-pin="([^"]*)"/g, (p, name) => {
      if (!from.got) return p;
      const track = from.got.info.pins[name];
      if (!track) die(`scene ${id}: data-pin="${name}", but ${from.name} pins ${Object.keys(from.got.info.pins).join(", ") || "nothing"} (shot.pin("${name}", ...))`);
      return `${p} data-pin-from="${from.begins}" data-pin-path="${pinPath(last === undefined ? track : track.slice(-1))}"`;
    })}</section>`;
  });
  return { src: html, used };
}

/** The Blender scenes of a built page, for the review packet. */
export function blenderIn(html) {
  return [...html.matchAll(/<section([^>]*)>([\s\S]*?)<\/section>/g)].flatMap((s) =>
    [...s[2].matchAll(/<figure([^>]*\bdata-blender(?:-last)?="[^"]*"[^>]*)>/g)].map(([, a]) => ({
      scene: attr(s[1], "data-scene"), script: attr(a, "data-blender") ?? `the last frame of ${attr(a, "data-blender-last")}`,
      quality: attr(a, "data-blender-quality") ?? "not drawn", engine: attr(a, "data-blender-engine") ?? "", start: +(attr(a, "data-blender-start") ?? 0), length: +(attr(a, "data-blender-length") ?? 0),
      beats: (attr(a, "data-blender-beats") ?? "").split("; ").filter(Boolean).map((b) => { const [name, at] = b.split(" "); return { name, at: +at }; }), cost: attr(a, "data-blender-cost") ?? "",
    })));
}

/** Stills of a scene at the given seconds, to `out`, in one start of Blender. */
export async function stills(scene, times, out, where) {
  mkdirSync(out, { recursive: true });
  const jobs = times.map((t) => [t, join(out, `${basename(scene.script, ".py")}-${t.toFixed(2).padStart(6, "0")}s.png`)]);
  const report = await draw(jobFor(scene, { stills: jobs }), where);
  return { files: jobs.map(([, f]) => f), report };
}

/** When to look: the start, just after each beat has had time to play, midway through the longest quiet stretch, and the end. */
export function lookTimes(length, beats) {
  const at = [0, ...Object.values(beats).map((t) => t + 0.7), length - 1 / FPS].map((t) => round(Math.max(0, Math.min(length - 1 / FPS, t)))).sort((a, b) => a - b);
  const gaps = at.slice(1).map((t, i) => [t - at[i], i]).sort((a, b) => b[0] - a[0]);
  if (gaps[0]?.[0] > 1.5) at.push(round(at[gaps[0][1]] + gaps[0][0] / 2));
  return [...new Set(at)].sort((a, b) => a - b);
}

/** What `figures` needs to know about a video, read the way build.mjs reads it. */
function pageContext(dir, src, quality) {
  if (!existsSync(join(dir, "timing.json"))) die("no timing.json yet: node bin/voice.mjs first (a scene's length and beats come from the voice)");
  const cfg = config(dir), timing = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")), theme = themeCss(cfg.theme, dir);
  const { moods } = resolveMoods(cfg, timing, src, theme, dir);
  const own = cssTokens([...src.matchAll(/<style>([\s\S]*?)<\/style>/g)].map((m) => m[1]).join("\n"));
  return { byId: Object.fromEntries(timing.scenes.map((s) => [s.id, s])), cueTime, quality,
    tokensAt: (at) => ({ ...(moods.findLast((m) => m.start <= at)?.tokens ?? cssTokens(theme)), ...own }) };
}

if (isEntry(import.meta.url)) {
  const started = Date.now(), dir = videoDir(process.argv[2]), argv = process.argv.slice(3);
  const only = argv[0] && !argv[0].startsWith("--") ? argv[0] : null;
  const src = readFileSync(join(dir, "scenes.html"), "utf8");
  const all = figures(src, dir, pageContext(dir, src, argv.includes("--final") ? "final" : "draft"));
  const picked = all.filter((f) => !only || f.id === only);
  if (!picked.length) die(only ? `no Blender figure in scene ${only} (there are: ${all.map((f) => f.id).join(", ") || "none"})` : "scenes.html has no data-blender figure");
  const at = flag("at");
  const times = at === undefined ? null : at.split(",").map(Number);
  if (times?.some((t) => !Number.isFinite(t) || t < 0)) die(`--at ${at}: seconds into the shot, separated by commas`);
  for (const f of picked) {
    const { length, beats } = f.scene;
    console.log(`${f.id}: ${f.name}, ${length} s; beats ${Object.entries(beats).map(([k, t]) => `${k} ${t}`).join(", ") || "(none)"}`);
    try {
      if (argv.includes("--clip")) { console.log(`  ${(await clip(f.scene, f.where)).file}`); continue; }
      const want = (times ?? lookTimes(length, beats)).map((t) => Math.min(t, length));
      const { files, report } = await stills(f.scene, want, join(dir, "review", "blender"), f.where);
      const sheet = join(dir, "review", "blender", `${basename(f.scene.script, ".py")}-sheet.jpg`), cols = Math.min(3, files.length), rows = Math.ceil(files.length / cols);
      const r = spawnSync("ffmpeg", ["-v", "error", "-y", ...files.flatMap((x) => ["-i", x]), "-filter_complex",
        `${files.map((_, i) => `[${i}]scale=960:540[s${i}]`).join(";")};${files.map((_, i) => `[s${i}]`).join("")}${files.length > 1 ? `xstack=inputs=${files.length}:fill=black:layout=${files.map((_, i) => `${(i % cols) * 960}_${Math.floor(i / cols) * 540}`).join("|")}` : "null"}`,
        "-frames:v", "1", "-update", "1", sheet], { encoding: "utf8" });
      if (r.status !== 0) die(`ffmpeg could not make the sheet: ${r.stderr}`);
      console.log(`  ${files.length} stills at ${want.join(", ")} s in ${report.build + report.draw} s\n  look at ${sheet} (${rows} by ${cols}, in time order)`);
    } catch (e) { die(`${f.where}: ${e.message}`); }
  }
  recordStep(dir, "blender", started, { scenes: picked.length });
}
