// Write the evidence a critic judges a video by: review/packet.md and review/frames/.
//   node bin/review.mjs videos/<name> [--frames cues|scenes]   (after bin/build.mjs)
// The packet holds what an agent cannot get by watching: the script with its timings, the
// speaking rate of each scene, the pauses, every cued element with the words being spoken
// when it lands, and how long each piece of on-screen text stays up against the time it
// takes to read. The frames are stills a moment after each cue lands and just before each
// scene ends; a critic looks at those instead of the MP4. Critics: skills/critic-loop.
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";
import { createHash } from "node:crypto";
import { BASE_SPM, BASE_WPM, HF, config, die, localDir, reviewPlan, round, run, syllables, videoDir, recordStep } from "./lib.mjs";
import { memeAlsoIn, memesIn, memesUsed } from "./meme.mjs";
import { creditLines, portraitsIn } from "./portrait.mjs";
import { footageIn } from "./footage.mjs";
import { blenderIn } from "./blender.mjs";
import { cacheDir as shotCacheDir, shotsIn } from "./shot.mjs";
import { moodRows } from "./moods.mjs";
import { overlaps } from "./overlap.mjs";
import { actOpenings, changeRhythm, channelDevices, devicesIn } from "./devices.mjs";
import { listenSection, voiceCheckSection } from "./hearback.mjs";
import { READ_CODE_TPS, READ_WPS, duplicateStills, elementAt, moveAside, newReadingText, readingQueue, settleFor, soundRows, stillStretches, words } from "./measure.mjs";


const STARTED = Date.now();
const dir = videoDir(process.argv[2]);
const cfg = config(dir);
for (const f of ["timing.json", "index.html"]) if (!existsSync(join(dir, f))) die(`no ${f} yet: npm run make first`);
const timing = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8"));
const html = readFileSync(join(dir, "index.html"), "utf8");

const element = (i) => elementAt(html, i);   // one copy of the rule, in bin/measure.mjs (D102)

const sceneEndOf = (id) => { const sc = timing.scenes.find((x) => x.id === id); return sc.start + sc.duration; };
const sceneAt = (t) => timing.scenes.find((s) => t >= s.start && t < s.start + s.duration) || timing.scenes.at(-1);
const sentenceAt = (t) => {
  const s = sceneAt(t);
  return s.sentences.find((x) => t >= x.start && t < x.start + x.duration) || null;
};

// Every cued element, in time order.
const cues = [];
for (const m of html.matchAll(/<\w+[^>]*?data-cue="([^"]*)" data-at="([\d.]+)"[^>]*>/g)) {
  const at = +m[2], scene = sceneAt(at), el = element(m.index);
  cues.push({ at, cue: m[1], anim: (m[0].match(/data-anim="([^"]*)"/) || [])[1] || "", scene: scene.id, text: el.text, span: [m.index, el.end], saying: sentenceAt(at + 0.15)?.text || "(between sentences)", up: round(scene.start + scene.duration - at) });
}
cues.sort((a, b) => a.at - b.at);

// Pauses: before each sentence, from the end of the one before it.
const pauses = [];
let prevEnd = 0, prev = "the start";
for (const s of timing.scenes) for (const x of s.sentences) {
  pauses.push({ at: round(prevEnd), length: round(x.start - prevEnd), between: `${prev} -> ${s.id}` });
  prevEnd = x.start + x.duration;
  prev = s.id;
}
pauses.push({ at: round(prevEnd), length: round(timing.total - prevEnd), between: `${prev} -> the end` });

// Stills: a moment after each cue lands and just before each scene ends; with the critic
// plan's frames dial at "scenes" (a quick review), only mid-scene and scene end.
const frameMode = reviewPlan(cfg).frames;
const times = (frameMode === "scenes"
  ? timing.scenes.flatMap((s) => [s.start + s.duration / 2, s.start + s.duration - 0.4])
  : [...cues.map((c) => c.at + settleFor(c.anim)), ...timing.scenes.map((s) => s.start + s.duration - 0.4)])
  .map(round).sort((a, b) => a - b)
  .filter((t, i, a) => t < timing.total && (i === 0 || t - a[i - 1] >= 0.4));
// Stills are taken into a fresh folder, so the folder holds this run's stills and nothing from an earlier build
// (D101, issue 139); the previous review/frames is moved to review/frames-stale/<time>/, never deleted.
const fdir = join(dir, "review", "frames"), staleDir = join(dir, "review", "frames-stale");
const stamp = new Date().toISOString().replace(/[:.]/g, "-");
const snap = async (to) => { mkdirSync(to, { recursive: true }); await run(HF, ["snapshot", dir, "--at", times.join(","), "--no-end", "-o", to]).catch((e) => die(e.message)); };
const stillsIn = (d) => readdirSync(d).filter((f) => /^frame-.*\.png$/.test(f)).sort().map((f) => ({ file: f, scene: sceneAt(+f.match(/at-([\d.]+)s/)[1]).id, hash: createHash("sha256").update(readFileSync(join(d, f))).digest("hex") }));
let fresh = join(dir, "review", `.frames-${stamp}`);
await snap(fresh);
// Byte-identical stills in different scenes mean a capture reused a page that had not settled (issue 160): take them once more.
let dups = duplicateStills(stillsIn(fresh));
if (dups.length) {
  console.log(`REVIEW retaking stills: ${dups.map((d) => d.files.join(" = ")).join("; ")} are byte-identical but in different scenes`);
  const again = join(dir, "review", `.frames-${stamp}-retake`);
  await snap(again);
  moveAside(fresh, staleDir, `${stamp}-identical-stills`);
  fresh = again;
  dups = duplicateStills(stillsIn(fresh));
}
moveAside(fdir, staleDir, stamp);
renameSync(fresh, fdir);
const frames = readdirSync(fdir).filter((f) => /^frame-.*\.png$/.test(f)).sort();
const sheets = readdirSync(fdir).filter((f) => /^contact-sheet.*\.jpg$/.test(f)).sort();
if (frames.length !== times.length) console.log(`REVIEW asked for ${times.length} stills and got ${frames.length}`);

const out = [];
const md = (rows, head) => [`| ${head.join(" | ")} |`, `|${head.map(() => "---").join("|")}|`, ...rows.map((r) => `| ${r.join(" | ").replace(/\n/g, " ")} |`)].join("\n");
out.push(`# Review packet: ${cfg.title}`, "", `Generated by bin/review.mjs from \`${basename(dir)}\`. Measurements, not judgments: the critics judge.`, "");
const speed = timing.speed ?? 1;
out.push(`Total ${timing.total} s, ${timing.scenes.length} scenes, voice ${timing.voice} (${timing.engine ?? "kokoro"}), speed ${speed}: the target is about ${Math.round(BASE_SPM * speed)} syllables a minute (about ${Math.round(BASE_WPM * speed)} words; words run high on short ones).`, "");
for (const f of ["sources.md", "critics.md", "brief.md"]) if (existsSync(join(dir, f))) out.push(`This video has \`${f}\`: read it.`);
for (const f of ["preferences.md", "critics.md"]) if (existsSync(join(localDir(), f))) out.push(`This machine has \`${join(localDir(), f)}\` (the person's own ${f === "critics.md" ? "bar" : "taste"}): read it.`);
out.push("", "## Script, as voiced", "");
for (const s of timing.scenes) {
  const speech = s.sentences.reduce((a, x) => a + x.duration, 0);
  const n = s.sentences.reduce((a, x) => a + words(x.text), 0);
  const syl = s.sentences.reduce((a, x) => a + x.text.split(/\s+/).reduce((b, w) => b + syllables(w), 0), 0);
  const perMin = (k) => (speech ? Math.round(k / (speech / 60)) : 0);
  out.push(`### ${s.id}  (${s.start} s to ${round(s.start + s.duration)} s, ${n} words; while speaking, ${perMin(syl)} syllables a minute, ${perMin(n)} words a minute)`, "");
  for (const x of s.sentences) out.push(`- ${x.start} s, ${x.duration} s: ${x.text}`);
  out.push("");
}
out.push(...voiceCheckSection(timing.voiceCheck));   // bin/voice.mjs: what hearing the takes back found
{
  const lf = join(dir, "assets", "listen.json"), nf = join(dir, "assets", "narration.wav");
  const listen = existsSync(lf) ? JSON.parse(readFileSync(lf, "utf8")) : null;
  const current = listen && existsSync(nf) && createHash("sha256").update(readFileSync(nf)).digest("hex").slice(0, 16) === listen.narration;
  out.push(...listenSection(listen, current));   // bin/listen.py: a second model on the finished track
}
out.push("## Pauses", "", "Silence before each sentence, and after the last.", "", md(pauses.map((p) => [p.at, p.length, p.between]), ["at (s)", "seconds", "between"]), "");
// Moods (D61): which look and music each section has, so a critic can judge where the video turns (critic-engagement).
if (cfg.moods && Object.keys(cfg.moods).length) {
  const src = readFileSync(join(dir, "scenes.html"), "utf8");
  const rows = moodRows(cfg, timing, src);
  out.push("## Moods", "", "Each section of the video and its mood: the look (a theme, then token overrides), the ambient and the music under it. Neighbouring sections should look and sound different, and each should fit what it says (`critic-engagement`); the look crossfades over 1.2 s at each change, and a new act's music hands off: the old bed fades from the act's last word and the new one swells in from its opening over 2 s.", "", md(rows, ["mood", "scenes", "starts (s)", "theme", "look overrides", "ambient", "music"]), "");
}
out.push("## Cues", "", `Each element that arrives on a word: when it lands, what is being said then, and how long it stays up. Reading time assumes ${READ_WPS} words a second for prose and ${READ_CODE_TPS} identifier tokens a second for code; "short" means it leaves before a viewer could read it while listening, and "late" means that, reading in order, the viewer cannot finish it before its scene ends.`, "");
// Reading is queued: a viewer reads in order, so text that lands together or in quick succession waits.
const queued = new Map();
for (const sc of timing.scenes) {
  const inScene = cues.filter((c) => c.scene === sc.id);
  const items = inScene.map((c, i) => ({ at: c.at, text: newReadingText(c, inScene.slice(0, i)), ref: c }));
  for (const q of readingQueue(items, sc.start + sc.duration)) queued.set(q.ref, q);
}
out.push(md(cues.map((c) => {
  const q = queued.get(c);
  const need = round(q.need);
  const flags = [c.up < need ? `short: stays up ${c.up}` : "", q.late ? `late: read by ${round(q.readBy)} s, the scene ends at ${round(sceneEndOf(c.scene))} s` : ""].filter(Boolean);
  return [c.at, c.scene, `\`${c.cue}\``, c.text.slice(0, 90), c.saying, `${c.up} s`, `${need} s`, flags.length ? `(${flags.join("; ")})` : ""];
}), ["at (s)", "scene", "cue", "on screen", "being said", "stays up", "needs", "flag"]), "");
const memes = memesIn(html);
if (memes.length) {
  out.push("## Memes", "", "Each meme is a third-party picture, fetched at build: a memegen template, or a clip (GIF, MP4 or WebM) the figure names. Credit it in `sources.md` (template and source), and judge that its text is short and readable (`critic-visuals`). An animated one is a video the build made, starting at its cue and looping to the end of its scene.", "");
  const used = memesUsed(), me = basename(dir);
  out.push(md(memes.map((x) => [`\`${x.id}\``, x.clip ? "animated" : "still", x.name, x.clip && x.clip !== x.source ? `${x.source} (clip: ${x.clip})` : x.source, x.lines.map((l) => l || "(blank)").join(" / "), memeAlsoIn(x, used, me)]), ["template", "kind", "name", "source", "lines", "also in"]), "");
}
const footage = footageIn(html);
if (footage.length) {
  out.push("## Footage", "", "The video's own recordings play once at 1x. A hold keeps the final frame on screen until the scene ends.", "");
  out.push(md(footage.map((x) => [x.scene, x.file, `${round(x.length)} s`, `${x.from} s`, `${x.start} s`, x.hold > 0 ? `yes, ${x.hold} s` : "no"]), ["scene", "file", "length", "from in file", "start in scene", "holds last frame"]), "");
}
const drawn = blenderIn(html);
if (drawn.length) {
  out.push("## Blender scenes", "", "Scenes drawn in 3D from a script beside the video (`bin/blender.mjs`), with the page's words over them. Judge whether each explains or moves the story in a way a page scene could not, whether what it shows is true at every moment, and whether it looks like the same film as its neighbours. A draft has a quarter of the pixels and half the frames: judge its movement and layout, never its sharpness.", "");
  out.push(md(drawn.map((x) => [x.scene, x.script, x.quality, x.engine, x.length ? `${x.start} s, for ${round(x.length)} s` : "still", x.beats.map((b) => `${b.name} at ${b.at} s`).join(", ") || "(none)", x.cost]), ["scene", "script", "quality", "renderer, samples", "in the scene", "beats", "cost to draw"]), "");
}
const portraits = portraitsIn(html);
if (portraits.length) {
  out.push("## Portraits", "", "Each portrait is a Wikimedia Commons photo, checked at build to be public domain, CC0, CC BY or CC BY-SA. Copy each row into `sources.md` (file page, author, licence, licence link). The credit is not drawn on the photo unless the theme or figure sets `--portrait-credit: block`; it goes in the video's description instead (*Credits*, below, and `review/credits.txt`).", "");
  out.push(md(portraits.map((x) => [`[${x.file.replace(/^File:/, "")}](${x.page.replace(/\(/g, "%28").replace(/\)/g, "%29")})`, x.author, x.licence, x.licenceUrl || "(none given)", x.credit]), ["file page", "author", "licence", "licence link", "credit"]), "");
}
const shots = shotsIn(html);
if (shots.length) {
  out.push("## Screenshots", "", "Each is a real page, captured in headless Chrome at build and kept in the cache (`bin/shot.mjs`): check that it shows what the narration says it shows (compare the frame with the capture it was cropped from: the copy in \`review/shots/\`, whose SHA-256 is listed), that the marked words are the ones meant, and that it is current enough. Credit each in `sources.md`.", "");
  // The capture each frame was cropped from: its cached file, its SHA-256, and a copy in review/shots/ a sandboxed critic can read (D101, issue 154).
  const shotsDir = join(dir, "review", "shots");
  const capture = (x) => {
    const cached = join(shotCacheDir(), x.key, "shot.png"), local = join(dir, "assets", "shots", `${x.key}.png`);
    const file = x.key && existsSync(cached) ? cached : x.key && existsSync(local) ? local : null;
    if (!file) return ["(not found)", "", ""];
    const bytes = readFileSync(file);
    mkdirSync(shotsDir, { recursive: true });
    writeFileSync(join(shotsDir, `${x.key}.png`), bytes);
    return [`\`${file}\``, `\`review/shots/${x.key}.png\``, `\`${createHash("sha256").update(bytes).digest("hex")}\``];
  };
  out.push(md(shots.map((x) => [x.source ? `${x.source} (captured from ${x.url})` : x.url, x.taken, x.find ? `"${x.find}"${x.marked ? "" : " (not marked)"}` : "(none)", ...capture(x)]), ["page", "captured", "marked words", "cached capture", "copy for critics", "SHA-256"]), "");
}
const credits = creditLines(portraits, shots);
if (credits.length) {
  out.push("## Credits", "", "For the video's description, ready to paste (also in `review/credits.txt`):", "", "```", ...credits, "```", "");
  writeFileSync(join(dir, "review", "credits.txt"), credits.join("\n") + "\n");
}
out.push("## Stillness", "", "The longest stretch of each scene in which nothing new appears: the scene's start, each cue and its end are the moments something changes.", "");
out.push(md(timing.scenes.map((sc) => {
  const st = stillStretches(sc, [...cues.filter((c) => c.scene === sc.id).map((c) => c.at), ...drawn.filter((d) => d.scene === sc.id).flatMap((d) => d.beats.map((b) => b.at))].sort((a, b) => a - b));
  return [sc.id, round(st.seconds), `${round(st.from)} s to ${round(st.to)} s`];
}), ["scene", "longest still stretch (s)", "between"]), "");
// Devices (bin/devices.mjs, D96): what editing moves this video makes, and which the person's other videos already made.
{
  const source = readFileSync(join(dir, "scenes.html"), "utf8");   // the same file the other videos are read from
  const mine = devicesIn(source), channel = channelDevices(), me = basename(dir);
  const others = [...channel.entries()].filter(([v]) => v !== me);
  const usedBy = (d) => others.filter(([, set]) => set.has(d)).length;
  out.push("## Devices", "", `The editing moves this video makes, read from \`scenes.html\`, and how many of the person's ${others.length} other ${others.length === 1 ? "video uses" : "videos use"} each. A move every other video also makes is a staple a returning viewer already expects; one no other video made is new to the channel. \`critic-novelty\` judges whether the video surprises within itself and against the channel.`, "");
  const rows = [...mine.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  // A piece drawn once that no other video has is this subject's own drawing, not an editing move: counted, not listed.
  const oneOff = rows.filter(([d, n]) => d.startsWith("piece: ") && n === 1 && usedBy(d) === 0);
  out.push(md(rows.filter((r) => !oneOff.includes(r)).map(([d, n]) => { const k = usedBy(d); return [d, n, `${k} of ${others.length}`, others.length && k === others.length ? "staple" : k === 0 ? "new to the channel" : ""]; }), ["device", "times here", "other videos using it", ""]), "");
  if (oneOff.length) out.push(`And ${oneOff.length} pieces drawn once for this subject alone (${oneOff.map(([d]) => d.slice(7)).join(", ")}).`, "");
  const ents = rows.filter(([d]) => d.startsWith("entrance: ")), entTotal = ents.reduce((a, [, n]) => a + n, 0);
  if (entTotal) out.push(`Entrances: the three most used are ${ents.slice(0, 3).map(([d, n]) => `${d.slice(10)} (${Math.round((100 * n) / entTotal)}%)`).join(", ")} of ${entTotal}.`, "");
  const acts = actOpenings(source);
  if (acts.length > 1) {
    out.push("How each act opens: its first scene's first cued piece and entrance, and the beat before its first word (`leads`).", "");
    out.push(md(acts.map((a) => [a.scene, a.mood || "(the video's own)", a.piece || "(none)", a.entrance || "(none)", cfg.leads?.[a.scene] !== undefined ? `${cfg.leads[a.scene]} s` : ""]), ["scene", "mood", "first piece", "entrance", "lead"]), "");
  }
  const beat = changeRhythm(cues.map((c) => c.at));
  if (beat) out.push(`Rhythm: ${beat.changes} changes on screen, a median of ${round(beat.median)} s apart; ${Math.round(beat.regular * 100)}% of the gaps fall within a quarter of that median (the higher, the more metronomic).`, "");
}
// Sound effects: bin/sfx.mjs wrote assets/sfx.json when it built the page.
const sfxRecord = existsSync(join(dir, "assets", "sfx.json")) ? JSON.parse(readFileSync(join(dir, "assets", "sfx.json"), "utf8")) : { events: [] };
out.push("## Sound effects", "");
if (sfxRecord.events.length) {
  const perMin = round(sfxRecord.events.length / (timing.total / 60));
  const beds = sfxRecord.beds ?? [];
  const pitch = beds.length > 1 ? `pitched sounds in the key of the bed under each one (${beds.map((b) => `${b.heard} from ${round(b.start)} s`).join(", ")})` : `pitched sounds in ${sfxRecord.tonic}${sfxRecord.key ? `, the bed's key (${sfxRecord.key.heard})` : ""}`;
  out.push(`${sfxRecord.events.length} sounds in ${timing.total} s (${perMin} a minute), set ${sfxRecord.under} dB under the voice (${sfxRecord.reference} LUFS), ${pitch}.\`at\` is where the sound lands; "audible" is the span in which it is within 20 dB of its own peak. The build refuses a run of one sound and any sound audible over a sentence's first word, so those cannot appear here; what is left to judge is whether each sound marks a thing moving, landing or arriving, whether it is felt rather than heard, and whether it lands with the picture.`, "");
  out.push(md(soundRows(sfxRecord, timing), ["at (s)", "scene", "sound", "on", "being said", "level", "audible", "flag"]), "");
} else {
  out.push("This video has no sound effects.", "");
}
// Overlaps: measured at every cue, so one a still would miss is still found (bin/overlap.mjs, D72).
const found = await overlaps(dir).catch((e) => { console.warn(`overlaps: not measured (${e.message})`); return null; });
out.push("## Overlaps", "");
if (found) writeFileSync(join(dir, "review", "overlaps.json"), JSON.stringify(found, null, 2) + "\n");
if (!found) out.push("Not measured: no Chrome to load the page in (`npx hyperframes browser ensure`). Look for text on text in every frame.", "");
else if (!found.length) out.push("None: at a moment after every cue and before every scene end, no visible text sat on other text or on a picture (`bin/overlap.mjs`).", "");
else {
  out.push(`${found.length} measured at a moment after every cue and before every scene end (\`bin/overlap.mjs\`, \`review/overlaps.json\`): visible text on other text or on a picture, and text cut off by the frame, its box or its SVG. Each is blocking unless the scene means it (a label on purpose over a picture); \`data-overlap="ok"\` on the element says so and removes it from this list.`, "");
  const over = found.filter((o) => (o.kind ?? "overlap") === "overlap"), clipped = found.filter((o) => (o.kind ?? "overlap") !== "overlap");
  if (over.length) out.push(md(over.map((o) => [o.from, round(o.to - o.from), o.scene, o.a, o.b, o.px]), ["from (s)", "lasts (s)", "scene", "this", "over this", "shared px²"]), "");
  if (clipped.length) out.push("Clipped text: a text that leaves the frame (`offframe`), runs past its own box (`overflow`) or past its SVG's viewport (`svgclip`), so part of it is cut off (D102).", "", md(clipped.map((o) => [o.from, round(o.to - o.from), o.scene, o.kind, o.a, o.b]), ["from (s)", "lasts (s)", "scene", "kind", "text", "how far"]), "");
  for (const o of over) console.log(`OVERLAP ${o.from} s ${o.scene}: "${o.a}" and "${o.b}"`);
  for (const o of clipped) console.log(`CLIPPED (${o.kind}) ${o.from} s ${o.scene}: "${o.a}", ${o.b}`);
}
out.push("## Frames", "", `In \`review/frames/\`, ${frames.length} stills (${frameMode === "scenes" ? "mid-scene and scene end only" : "after each cue and at each scene end"}); ${sheets.map((f) => `\`${f}\``).join(", ")} show them together.`, "");
const sceneEnd = (t) => timing.scenes.some((s) => Math.abs(s.start + s.duration - 0.4 - t) < 0.01);
const near = (t) => cues.filter((c) => Math.abs(c.at + settleFor(c.anim) - t) < 0.01).map((c) => `after \`${c.cue}\``).join(", ") || (sceneEnd(t) ? "scene end" : "mid-scene");
if (dups.length) {
  const msg = `WARNING: ${dups.map((d) => d.files.join(" = ")).join("; ")} stayed byte-identical in different scenes after a retake. They cannot all show their own scene: do not judge those frames, and look at the scenes at those times by other means (issue 160).`;
  out.push(`**${msg}**`, "");
  console.log(`REVIEW ${msg}`);
}
if (frames.length !== times.length) out.push(`**WARNING: ${times.length} stills were asked for and ${frames.length} were taken.**`, "");
out.push(md(frames.map((f) => {
  const t = +f.match(/at-([\d.]+)s/)[1];
  return [f, t, sceneAt(t).id, near(t), sentenceAt(t)?.text || "(pause)"];
}), ["file", "at (s)", "scene", "taken", "being said"]), "");
writeFileSync(join(dir, "review", "packet.md"), out.join("\n"));
console.log(`review/packet.md: ${cues.length} cues, ${sfxRecord.events.length} sounds, ${frames.length} frames`);
recordStep(dir, "review", STARTED, { frames: frames.length });
