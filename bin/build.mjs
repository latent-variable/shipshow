// Write a video's HyperFrames composition from its scenes, script and voice timing.
//   node bin/build.mjs videos/<name>          (run bin/voice.mjs first)
// Reads scenes.html: a <style>, one <section data-scene="<script file name>"> per scene, and
// optionally a <script> that adds to the timeline. Inside a scene, an element with
//   data-cue="word"     arrives when the voice says the first word starting with "word"
//   data-cue="word#2"   ... the second one
//   data-cue="+1.5"     ... 1.5 s into the scene
// and data-anim says how (kit/kit.js); a section's data-transition and data-camera override the
// theme's. A <figure class="ss-meme" data-meme="<memegen id>"> (or data-clip="<url or file>" for any
// GIF, MP4 or WebM) with a <span> per line is a meme (bin/meme.mjs); a moving one becomes a video; a
// <figure class="ss-portrait" data-commons="File:..."> is a credited Wikimedia Commons photo (bin/portrait.mjs).
// <figure class="ss-shot" data-shot="<url>"> is a screenshot of a real page, taken in headless Chrome (bin/shot.mjs).
// The look is the theme (video.json "theme", themes/ or local/themes/) under the
// video's own styles, and video.json "flair" overrides the theme's motion. Captions are the
// script's own words, one line at a time. Writes index.html, meta.json, assets/vendor/gsap.min.js
// and assets/theme/ (the theme's fonts and images).
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";
import { MEME_FONTS_CSS, memeScene } from "./meme.mjs";
import { liftFrames } from "./frame.mjs";
import { footageScene } from "./footage.mjs";
import { portraitScene } from "./portrait.mjs";
import { shotScene } from "./shot.mjs";
import { picturesCache, restorePictures, storePictures } from "./pictures.mjs";
import { REPO, config, die, dropsIn, unbalancedTags, flairCss, musicBed, norm, round, seedFor, themeCss, videoDir, recordStep, missingLocalFiles, renderSettings } from "./lib.mjs";
import { resolveMoods } from "./moods.mjs";
import { sfxTrack } from "./sfx.mjs";
import { escapeHtml as esc } from "./html.mjs";

const CUE_LEAD = 0.15;      // a piece lands just before its word, so the eye gets there with the ear
const LINE_WORDS = 12;      // the longest caption line
const WEAK = new Set(["a", "an", "the", "to", "of", "and", "or", "but", "in", "on", "at", "for", "with", "by", "as", "its", "their", "that"]); // never the last word of a line

const STARTED = Date.now();
const dir = videoDir(process.argv[2]);
const cfg = config(dir);
if (!existsSync(join(dir, "timing.json"))) die("no timing.json yet: node bin/voice.mjs first");
const timing = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8"));
const theme = themeCss(cfg.theme, dir);
// Captions: "plain" shows each line whole; "karaoke" lights each word as the voice reaches it,
// in shorter lines (theme tokens --cap-style and --cap-words).
const token = (name, fallback) => theme.match(new RegExp(`${name}:\\s*([\\w.-]+)`))?.[1] ?? fallback;
const KARAOKE = token("--cap-style", "plain") === "karaoke";
const CAP_WORDS = +token("--cap-words", LINE_WORDS);
const byId = Object.fromEntries(timing.scenes.map((s) => [s.id, s]));

/** The time of each word of a sentence when it was timed from what was heard (bin/voice.mjs, Whisper), else null. */
const heardAts = (s) => (s.words?.length === s.text.split(" ").length ? s.words.map((x) => x.at) : null);

/** Every word of a scene with the time the voice reaches it: when Whisper heard it, else its share of its sentence's letters. */
function wordTimes(scene) {
  const out = [];
  for (const s of scene.sentences) {
    const words = s.text.split(" ");
    const heard = heardAts(s);
    const total = s.text.replace(/\s/g, "").length || 1;
    let before = 0;
    words.forEach((w, k) => {
      out.push({ word: w, at: heard ? heard[k] : s.start + (before / total) * s.duration });
      before += w.length;
    });
  }
  return out;
}

function cueTime(scene, cue, where) {
  if (/^\+\d+(\.\d+)?$/.test(cue)) return round(scene.start + parseFloat(cue));
  const [word, nth = "1"] = cue.split("#");
  const hits = wordTimes(scene).filter((w) => norm(w.word).startsWith(norm(word)));
  if (hits.length < +nth) die(`${where}: data-cue="${cue}", but scene ${scene.id} says "${word}" ${hits.length} time(s)`);
  // A bare word that occurs more than once lands on the first, which is easy to miss
  // ("picture" also matches "pictures"): say so, and how to pick another.
  if (!cue.includes("#") && hits.length > 1) {
    console.warn(`${where}: data-cue="${cue}" matches ${hits.length} words (${hits.map((h) => h.word).join(", ")}); landing on the first. Add #2, #3... to pick another.`);
  }
  return round(Math.max(scene.start + 0.1, hits[+nth - 1].at - CUE_LEAD));
}

/** A sentence cut into caption lines: at a comma or colon once a few words are in, and at CAP_WORDS (a line never ends on a function word). */
function lines(text) {
  const out = [];
  let cur = [];
  for (const w of text.split(" ")) {
    cur.push(w);
    if ((/[,:]$/.test(w) && cur.length >= Math.min(5, Math.ceil(CAP_WORDS / 2))) || cur.length >= CAP_WORDS) {
      const carry = [];
      // A line of nothing but function words has no line to stay on, so it all carries, unless it is
      // already at the limit: then the limit wins and it is kept whole.
      if (cur.length < CAP_WORDS || !cur.every((x) => WEAK.has(norm(x)))) {
        while (cur.length && WEAK.has(norm(cur[cur.length - 1]))) carry.unshift(cur.pop());
      }
      if (cur.length) out.push(cur);
      cur = carry;
    }
  }
  if (cur.length) cur.length < 3 && out.length ? out[out.length - 1].push(...cur) : out.push(cur);
  return out.map((l) => l.join(" "));
}

function captions() {
  const caps = [];
  for (const scene of timing.scenes) {
    for (const s of scene.sentences) {
      const total = s.text.replace(/\s/g, "").length || 1;
      const heard = heardAts(s);
      let before = 0, seen = 0;
      for (const line of lines(s.text)) {
        const len = line.replace(/\s/g, "").length;
        const names = line.split(" ");
        if (heard) {
          // timed from what was heard: the line starts on its first word and lasts to the next line's first word
          const next = heard[seen + names.length] ?? s.start + s.duration;
          caps.push({ t: heard[seen], e: next + 0.3, text: line, words: names.map((w, k) => ({ w, at: round(heard[seen + k]) })) });
          seen += names.length;
        } else {
          const at = (n) => round(s.start + (n / total) * s.duration);
          let into = before;
          const words = names.map((w) => ((into += w.length), { w, at: at(into - w.length) }));
          caps.push({ t: s.start + (before / total) * s.duration, e: s.start + ((before + len) / total) * s.duration + 0.3, text: line, words });
        }
        before += len;
      }
    }
  }
  // One track: a line ends before the next one starts.
  caps.forEach((c, i) => {
    if (caps[i + 1]) c.e = Math.min(c.e, caps[i + 1].t - 0.02);   // under one frame at 30 fps
  });
  return caps
    .map((c, i) => {
      const body = KARAOKE ? c.words.map((x) => `<b class="w" data-word-at="${x.at}">${esc(x.w)}</b>`).join(" ") : esc(c.text);
      return `        <div id="cap-${String(i).padStart(3, "0")}" class="clip cap" data-start="${round(c.t)}" data-duration="${round(c.e - c.t)}" data-track-index="20"><span>${body}</span></div>`;
    })
    .join("\n");
}

// scenes.html: its styles, its script, and its sections.
const src = readFileSync(join(dir, "scenes.html"), "utf8");
const pictures = picturesCache();
const stalePictures = [];
if (pictures) { // generated pictures outlive the worktree (D112): keep what is here, bring back what is not
  storePictures(pictures, dir);
  const { restored, stale } = restorePictures(pictures, dir);
  if (restored.length) console.log(`restored ${restored.length} generated picture(s) from ${pictures}`);
  stalePictures.push(...stale);
}
{ // a picture a scene draws that is not here (a generated image is not committed, D87) would render as nothing
  const missing = missingLocalFiles(src, dir);
  const why = (m) => stalePictures.find((s) => join("assets", s.picture) === m)?.why;
  if (missing.length) die(`scenes.html draws files that are not here (a generated image is not committed: make it again from its prompt):\n  ${missing.map((m) => why(m) ? `${m} (kept, but not restored: ${why(m)})` : m).join("\n  ")}`);
}
const { moods, fonts: moodFonts, warnings: moodWarnings } = resolveMoods(cfg, timing, src, theme, dir);
for (const w of moodWarnings) console.warn(w);
const styles = [...src.matchAll(/<style>([\s\S]*?)<\/style>/g)].map((m) => m[1]).join("\n");
const script = [...src.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]).join("\n");
const lifted = liftFrames(src, (qualified, where, kind) => {
  const colon = qualified.indexOf(":");
  if (colon < 1) die(`${where}: data-${kind}="${qualified}" needs a scene-qualified cue (<scene>:<cue>)`);
  const id = qualified.slice(0, colon), scene = byId[id];
  if (!scene) die(`${where}: data-${kind}="${qualified}" names unknown scene ${id}`);
  return cueTime(scene, qualified.slice(colon + 1), where);
});
const seen = new Set(), bodies = [];
const sections = await Promise.all([...lifted.scenes.matchAll(/<section([^>]*)>([\s\S]*?)<\/section>/g)].map(async (m) => {
  const id = (m[1].match(/data-scene="([^"]+)"/) || [])[1];
  if (!id) die(`scenes.html has a <section> with no data-scene: <section${m[1]}>`);
  const scene = byId[id];
  if (!scene) die(`scenes.html names scene ${id}, which has no script/${id}.txt (or run voice.mjs again)`);
  const off = unbalancedTags(m[2]);
  if (off.length) die(`scene ${id}: ${off.map((t) => `<${t.tag}> opened ${t.opened} times, closed ${t.closed}${t.early ? ", one closed before it was opened" : ""}`).join("; ")}. An unclosed or extra tag ends the page early and the kit makes no timeline (D97)`);
  seen.add(id);
  // bin/shot.mjs: a screenshot of a real page; bin/portrait.mjs: a Commons photo and its credit; bin/meme.mjs: a meme figure's picture and text boxes; an animated one is a video that starts at its cue and runs to the scene's end
  const withMemes = await memeScene(await portraitScene(await shotScene(m[2], dir, id), dir, id), dir, id, { start: scene.start, end: round(scene.start + scene.duration - 0.01), at: (cue) => cueTime(scene, cue, `scene ${id}`) });
  const withFootage = footageScene(withMemes, dir, id, { start: scene.start, end: round(scene.start + scene.duration - 0.01), at: (cue) => cueTime(scene, cue, `scene ${id}`) });
  const body = withFootage.replace(/data-cue="([^"]+)"/g, (_, cue) => `data-cue="${cue}" data-at="${cueTime(scene, cue, `scene ${id}`)}"`);
  // 10 ms short of the next scene: scenes share a track, and touching ends read as an overlap.
  const attrs = m[1].replace(/\s*class="([^"]*)"/, "");
  // A scene with a video is not itself timed: HyperFrames cannot place a video inside a timed
  // element (its frame extractor and its visibility disagree), so the scene keeps its times in
  // data-scene-* for kit.js, which already shows and hides every scene on the GSAP timeline.
  const hasVideo = /<video[\s>]/.test(body);
  const cls = [hasVideo ? "" : "clip", "scene", (m[1].match(/class="([^"]*)"/) || [])[1]].filter(Boolean).join(" ");
  bodies.push({ id, body });
  const times = hasVideo ? `data-scene-start="${scene.start}" data-scene-duration="${round(scene.duration - 0.01)}"` : `data-start="${scene.start}" data-duration="${round(scene.duration - 0.01)}" data-track-index="1"`;
  return `      <section${attrs} id="scene-${id}" class="${cls}" ${times}>\n        <div class="inner"><div class="cam">${body}</div></div>\n      </section>`;
}));
const missing = timing.scenes.filter((s) => !seen.has(s.id)).map((s) => s.id);
if (missing.length) die(`scenes.html has no <section data-scene> for: ${missing.join(", ")}`);

// kit/base.css names the meme fonts on every page, so every page declares and ships them, meme or not: a page that
// named them undeclared failed hyperframes lint on a video with no meme (#103).
cpSync(join(REPO, "kit", "fonts"), join(dir, "assets", "memes", "fonts"), { recursive: true });
const music = musicBed(dir, cfg.music, timing, moods, dropsIn(bodies));
let sfx = null;
try { sfx = sfxTrack({ dir, cfg, timing, sections: bodies, frame: lifted.frames, script, moods }); } catch (e) { die(`sound effects: ${e.message}`); }
const html = readFileSync(join(REPO, "kit", "shell.html"), "utf8")
  .replace("{{music}}", music ? `<audio id="music" src="assets/music.wav" data-start="0" data-duration="${timing.total}" data-track-index="31" data-volume="1"></audio>` : "")
  .replace("{{sfx}}", sfx ? `<audio id="sfx" src="assets/sfx.wav" data-start="0" data-duration="${timing.total}" data-track-index="32" data-volume="1"></audio>` : "")
  .replaceAll("{{title}}", esc(cfg.title))
  .replaceAll("{{total}}", String(timing.total))
  .replace("{{theme}}", () => theme + (moodFonts ? "\n" + moodFonts : ""))
  .replace("{{base}}", () => readFileSync(join(REPO, "kit", "base.css"), "utf8"))
  .replace("{{flair}}", () => flairCss(cfg.flair))
  .replaceAll("{{seed}}", String(cfg.seed ?? seedFor(basename(dir))))
  .replace("{{styles}}", () => MEME_FONTS_CSS + "\n" + styles)
  .replace("{{scenes}}", () => sections.join("\n"))
  .replace("{{frame}}", () => lifted.frames ? `<div id="frame">${lifted.frames}</div>` : "")
  .replace("{{captions}}", () => captions())
  .replace("{{moods}}", () => moods.length ? `const MOODS = ${JSON.stringify(moods).replace(/</g, "\\u003c")};\n` : "")
  .replace("{{kit}}", () => readFileSync(join(REPO, "kit", "kit.js"), "utf8").trimEnd())
  .replace("{{script}}", () => script);
writeFileSync(join(dir, "index.html"), html);
// the theme is recorded so a later change of video.json "theme" is seen as a stale page (pageProblem, #263)
writeFileSync(join(dir, "meta.json"), JSON.stringify({ id: basename(dir), name: cfg.title, theme: cfg.theme, renderSettings: renderSettings(dir, sfx?.inputs || []) }, null, 2) + "\n");

// GSAP from this repo's own install, so a render needs no network.
const gsap = join(REPO, "node_modules", "gsap", "dist", "gsap.min.js");
if (!existsSync(gsap)) die("GSAP is not installed here: npm install");
mkdirSync(join(dir, "assets", "vendor"), { recursive: true });
copyFileSync(gsap, join(dir, "assets", "vendor", "gsap.min.js"));

console.log(`index.html: ${timing.scenes.length} scenes, ${timing.total} s, theme ${cfg.theme}${music ? ", music" : ""}${sfx ? `, ${sfx.events.length} sound effect${sfx.events.length > 1 ? "s" : ""}` : ""}`);
recordStep(dir, "build", STARTED, { scenes: timing.scenes.length, video: timing.total });
