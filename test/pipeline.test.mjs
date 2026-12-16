// The parts that would go wrong quietly: a sentence split in the wrong place, a pronunciation
// swap that hits part of a word, a cue or caption at the wrong time. No Kokoro needed: the
// build test writes its own timing.json, as bin/voice.mjs would.
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { REPO, outName, readWav, sentences, spoken, writeWav } from "../bin/lib.mjs";
process.env.SHIPSHOW_TAKES_CACHE = "off";   // the voice runs here use fake workers: never read or write the real take cache (D106)

test("sentences end at . ! or ? and a space, not inside a number or a file name", () => {
  assert.deepEqual(sentences("It costs 3.5 dollars. Open index.html now! Ready?  Yes."), [
    "It costs 3.5 dollars.", "Open index.html now!", "Ready?", "Yes.",
  ]);
});

test("say swaps whole words only", () => {
  const say = { MP4: "M P 4", HyperFrames: "Hyper Frames" };
  assert.equal(spoken("An MP4, drawn by HyperFrames.", say), "An M P 4, drawn by Hyper Frames.");
  assert.equal(spoken("MP4s and HyperFramesJS stay as written.", say), "MP4s and HyperFramesJS stay as written.");
});

test("say never swaps a number inside a longer one, whatever the key order", () => {
  const say = { "$1,250": "twelve fifty dollars", "250": "two fifty", "1": "one" };   // "250" and "1" iterate first
  assert.equal(spoken("At 250 contacts, $1,250 to build, version 2.50.", say),
    "At two fifty contacts, twelve fifty dollars to build, version 2.50.");
  assert.equal(spoken("Tier 1 costs 1,500.", say), "Tier one costs 1,500.");
  assert.equal(spoken("C.3 is out.", { C: "see" }), "see.3 is out.");   // a word key keeps matching beside a number
});

test("a WAV survives a write and a read", () => {
  const path = join(mkdtempSync(join(tmpdir(), "kx-test-")), "a.wav");
  const samples = Int16Array.from([0, 1, -1, 32767, -32768]);
  writeWav(path, { rate: 24000, channels: 1, samples });
  const back = readWav(path);
  assert.equal(back.rate, 24000);
  assert.deepEqual([...back.samples], [...samples]);
});

test("build puts each cue on its word and each caption on its sentence", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  // Scene two: "This is the second scene." 2.0-4.0 s, then "A box appears when the voice says box." 4.5-7.5 s.
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 9,
    scenes: [
      { id: "01-intro", start: 0, duration: 4, sentences: [{ text: "This is the first scene. Each sentence is voiced on its own.", start: 0.5, duration: 3 }] },
      { id: "02-idea", start: 4, duration: 5, sentences: [
        { text: "This is the second scene.", start: 4.5, duration: 2 },
        { text: "A box appears when the voice says box.", start: 7, duration: 1.5 },
      ] },
    ],
  }));
  mkdirSync(join(dir, "assets"), { recursive: true });
  execFileSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir]);
  const html = readFileSync(join(dir, "index.html"), "utf8");

  // "box#2" is the last word: 27 of the sentence's 31 letters in, so 7 + 27/31 * 1.5, less the 0.15 s lead.
  const at = +html.match(/data-cue="box#2" data-at="([\d.]+)"/)[1];
  assert.equal(at, Math.round((7 + (27 / 31) * 1.5 - 0.15) * 100) / 100);
  assert.match(html, /data-cue="\+0.2" data-at="4.2"/);
  assert.match(html, /id="scene-02-idea" class="clip scene" data-start="4" data-duration="4.99"/);
  assert.match(html, /data-start="7" data-duration="[\d.]+" data-track-index="20"><span>A box appears when the voice says box.<\/span>/);
});

test("a caption never ends on a function word, even when carrying it leaves a short line", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  // The comma ends the line at five words; "to," "a" and "the" all carry, leaving "First fish".
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 11,
    scenes: [
      { id: "01-intro", start: 0, duration: 4, sentences: [{ text: "First fish the a to, then they swim away.", start: 0.5, duration: 3 }] },
      { id: "02-idea", start: 4, duration: 7, sentences: [
        { text: "A box appears when the voice says box.", start: 4.5, duration: 3 },
        // A whole run of function words before a comma has nothing to stay behind: it joins the next line.
        { text: "A to in of and, first they swim away.", start: 7.8, duration: 1 },
        // Twelve function words reach the line limit: the limit wins, and the line is kept whole.
        { text: "and or but of to in on at for with by as, then dogs bark loudly today.", start: 9, duration: 2 },
      ] },
    ],
  }));
  mkdirSync(join(dir, "assets"), { recursive: true });
  execFileSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir]);
  const html = readFileSync(join(dir, "index.html"), "utf8");
  const caps = [...html.matchAll(/class="clip cap"[^>]*><span>([^<]*)<\/span>/g)].map((m) => m[1]);
  assert.deepEqual(caps.slice(0, 2), ["First fish", "the a to, then they swim away."]);
  assert.ok(caps.includes("A to in of and, first they swim away."), `a stranded line in ${JSON.stringify(caps)}`);
  assert.ok(caps.includes("and or but of to in on at for with by as,") && caps.includes("then dogs bark loudly today."), `the 12-word limit was not kept in ${JSON.stringify(caps)}`);
  for (const c of caps) assert.ok(c.split(" ").length <= 12, `"${c}" is over 12 words`);
  // Only a line already at the 12-word limit may end on one (the limit wins, as above).
  for (const c of caps.filter((c) => c.split(" ").length < 12)) assert.doesNotMatch(c, /\b(a|an|the|to|of|and|or|but|in|on|at|for|with|by|as|its|their|that)[.,]?$/i, `"${c}" ends on a function word`);
});

test("build stops on a cue word the scene never says", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "scenes.html"), readFileSync(join(dir, "scenes.html"), "utf8").replace('data-cue="box#2"', 'data-cue="giraffe"'));
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 4,
    scenes: [
      { id: "01-intro", start: 0, duration: 2, sentences: [{ text: "This is the first scene.", start: 0.5, duration: 1 }] },
      { id: "02-idea", start: 2, duration: 2, sentences: [{ text: "A box appears.", start: 2.5, duration: 1 }] },
    ],
  }));
  assert.throws(() => execFileSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { stdio: "pipe" }), /giraffe/);
});

test("build warns when a bare cue word occurs more than once in its scene", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "scenes.html"), readFileSync(join(dir, "scenes.html"), "utf8").replace('data-cue="box#2"', 'data-cue="box"'));
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 4,
    scenes: [
      { id: "01-intro", start: 0, duration: 2, sentences: [{ text: "This is the first scene.", start: 0.5, duration: 1 }] },
      { id: "02-idea", start: 2, duration: 2, sentences: [{ text: "A box appears when the voice says box.", start: 2.5, duration: 1 }] },
    ],
  }));
  const r = spawnSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { encoding: "utf8" });
  assert.equal(r.status, 0);
  assert.match(r.stderr, /data-cue="box" matches 2 words/);
});

test("skills link from skills/ and local/skills/, and a local one cannot shadow a shared one", async () => {
  const { readlinkSync } = await import("node:fs");
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  for (const d of ["skills/explainer-video", "local/skills/critic-mine", "local/skills/explainer-video"]) {
    mkdirSync(join(root, d), { recursive: true });
    writeFileSync(join(root, d, "SKILL.md"), "---\nname: x\n---\n");
  }
  const r = spawnSync(process.execPath, [join(REPO, "bin", "link-skills.mjs"), root], { encoding: "utf8" });
  assert.equal(r.status, 0);
  assert.equal(readlinkSync(join(root, ".claude/skills/explainer-video")), join("..", "..", "skills", "explainer-video"));
  assert.equal(readlinkSync(join(root, ".claude/skills/critic-mine")), join("..", "..", "local", "skills", "critic-mine"));
  assert.match(r.stderr, /local\/skills\/explainer-video has the same name as a shared skill/);
});

test("renders of two folders that share a name do not overwrite each other", () => {
  assert.equal(outName(join(REPO, "videos", "how-it-works")), "how-it-works");
  assert.notEqual(outName(join(REPO, "local", "videos", "a", "demo")), outName(join(REPO, "local", "videos", "b", "demo")));
});

test("speed: --speed beats video.json beats local/config.json beats 1.25, and scales Kokoro's base pace", async () => {
  const { config, BASE_PACE, DEFAULT_SPEED } = await import("../bin/lib.mjs");
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const dir = join(root, "v"), local = join(root, "local");
  mkdirSync(dir); mkdirSync(local);
  process.env.SHIPSHOW_LOCAL = local;
  try {
    writeFileSync(join(dir, "video.json"), "{}");
    assert.equal(config(dir, []).speed, DEFAULT_SPEED);
    writeFileSync(join(local, "config.json"), JSON.stringify({ speed: 1.4 }));
    assert.equal(config(dir, []).speed, 1.4);
    writeFileSync(join(dir, "video.json"), JSON.stringify({ speed: 1.1 }));
    assert.equal(config(dir, []).speed, 1.1);
    const cli = config(dir, ["node", "voice.mjs", dir, "--speed", "1.5"]);
    assert.equal(cli.speed, 1.5);
    assert.equal(cli.kokoroSpeed, Math.round(BASE_PACE * 1.5 * 1000) / 1000);
    assert.equal(config(dir, ["--speed=0.9"]).speed, 0.9);
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
});

test("speed: an essay with no speed of its own is read at the voice's pace; video.json and local/config.json still win", async () => {
  const { config, DEFAULT_SPEED, ESSAY_SPEED } = await import("../bin/lib.mjs");
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const dir = join(root, "v"), local = join(root, "local");
  mkdirSync(dir); mkdirSync(local);
  process.env.SHIPSHOW_LOCAL = local;
  try {
    writeFileSync(join(dir, "video.json"), JSON.stringify({ kind: "essay" }));
    assert.equal(config(dir, []).speed, ESSAY_SPEED);
    assert.notEqual(ESSAY_SPEED, DEFAULT_SPEED, "the essay default differs, or this test proves nothing");
    writeFileSync(join(dir, "video.json"), JSON.stringify({ kind: "decision" }));
    assert.equal(config(dir, []).speed, DEFAULT_SPEED, "other kinds keep the default");
    writeFileSync(join(dir, "video.json"), JSON.stringify({ kind: "essay", speed: 1.1 }));
    assert.equal(config(dir, []).speed, 1.1, "an essay's own speed wins");
    writeFileSync(join(dir, "video.json"), JSON.stringify({ kind: "essay" }));
    writeFileSync(join(local, "config.json"), JSON.stringify({ speed: 1.3 }));
    assert.equal(config(dir, []).speed, 1.3, "the person's own speed wins");
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
});

test("themes: a local theme wins over a shared one, its files are copied and its url()s rewritten", async () => {
  const { themeDir, themeCss } = await import("../bin/lib.mjs");
  const local = mkdtempSync(join(tmpdir(), "kx-test-"));
  mkdirSync(join(local, "themes", "shipshow", "fonts"), { recursive: true });
  writeFileSync(join(local, "themes", "shipshow", "theme.css"), ':root{--accent:#123456} @font-face{src:url("fonts/brand.woff2")} .l{background:url(./logo.svg)} .d{background:url(data:image/png;base64,AA)}');
  writeFileSync(join(local, "themes", "shipshow", "fonts", "brand.woff2"), "font");
  process.env.SHIPSHOW_LOCAL = local;
  try {
    assert.equal(themeDir("shipshow"), join(local, "themes", "shipshow"));
    const video = mkdtempSync(join(tmpdir(), "kx-test-"));
    const css = themeCss("shipshow", video);
    assert.match(css, /url\("assets\/theme\/fonts\/brand\.woff2"\)/);
    assert.match(css, /url\(assets\/theme\/logo\.svg\)/);
    assert.match(css, /url\(data:image\/png;base64,AA\)/);
    assert.equal(readFileSync(join(video, "assets", "theme", "fonts", "brand.woff2"), "utf8"), "font");
    assert.equal(themeDir("paper"), join(REPO, "themes", "paper"));
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
});

test("flair: a known token becomes a #root override; an unknown value stops the build", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 4,
    scenes: [
      { id: "01-intro", start: 0, duration: 2, sentences: [{ text: "This is the first scene.", start: 0.5, duration: 1 }] },
      { id: "02-idea", start: 2, duration: 2, sentences: [{ text: "A box appears when the voice says box.", start: 2.5, duration: 1 }] },
    ],
  }));
  const env = { ...process.env, SHIPSHOW_LOCAL: mkdtempSync(join(tmpdir(), "kx-test-")) };
  const vj = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  writeFileSync(join(dir, "video.json"), JSON.stringify({ ...vj, flair: { transition: "zoom", ambient: "grid" } }));
  execFileSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { env, stdio: "pipe" });
  const html = readFileSync(join(dir, "index.html"), "utf8");
  assert.match(html, /#root \{\n  --transition: zoom;\n  --ambient: grid;\n\}/);
  assert.match(html, /--accent: #ffb454/);                       // the default theme, shipshow
  writeFileSync(join(dir, "video.json"), JSON.stringify({ ...vj, flair: { transition: "spin" } }));
  assert.throws(() => execFileSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { env, stdio: "pipe" }), /transition is "spin"/);
});

test("ambient layers are seeded: the same video draws the same frame at any time, in any order, with no clock or Math.random", async () => {
  // kit/kit.js runs in a sandbox with a bare page and a GSAP that records what it is asked to do;
  // each layer's motion is sampled through its modifiers, as a render worker seeking anywhere would.
  const { runInNewContext } = await import("node:vm");
  const kit = readFileSync(join(REPO, "kit", "kit.js"), "utf8");
  const run = (ambient, seed) => {
    const made = [];
    const el = (tag) => {
      const e = { tag, id: "", className: "", style: {}, attrs: {}, children: [], html: "", flick: null,
        setAttribute(k, v) { this.attrs[k] = v; }, hasAttribute(k) { return k in this.attrs; },
        appendChild(c) { this.children.push(c); return c; }, insertBefore(c) { this.children.push(c); return c; },
        set innerHTML(v) { this.html = v; }, get innerHTML() { return this.html; },
        querySelectorAll(sel) {   // only the skyline asks: its flickering windows
          if (sel !== ".fl") return [];
          this.flick ||= (this.html.match(/class="fl"/g) || []).map(() => el("rect"));
          return this.flick;
        } };
      made.push(e);
      return e;
    };
    const root = el("div"), ambientEl = el("div"), progress = el("div"), caps = el("div");
    const tokens = { "--ambient": ambient, "--progress": "off", "--grain-fps": "12" };
    const record = [];
    const id = (t) => (typeof t === "object" && t && made.includes(t) ? `#${made.indexOf(t)}` : String(t));
    const tl = {};
    for (const verb of ["to", "fromTo", "set"]) tl[verb] = (t, ...args) => { record.push({ verb, target: id(t), args }); return tl; };
    const gsap = { timeline: () => tl, set: (t, vars) => record.push({ verb: "gsap.set", target: id(t), args: [vars] }) };
    const document = {
      getElementById: (k) => ({ root, ambient: ambientEl, progress }[k]),
      querySelector: (s) => (s === ".caps" ? caps : null), querySelectorAll: () => [], createElement: el,
    };
    const ctx = { TOTAL: 120, SEED: seed, gsap, document, window: {}, getComputedStyle: () => ({ getPropertyValue: (k) => tokens[k] || "" }), console };
    runInNewContext(`Math.random = () => { throw new Error("Math.random"); }; Date.now = () => { throw new Error("Date.now"); };\n${kit}`, ctx);
    // What the page looks like (each element's styles, attributes and markup) and where every driven
    // property is at a spread of times, sampled backwards so no sample can lean on the one before.
    const times = [0, 0.04, 1, 1.01, 1.5, 7.3, 33.33, 59.9, 119.96].reverse();
    const motion = record.filter((r) => r.args[1] && r.args[1].modifiers).map((r) => ({ target: r.target,
      at: Object.fromEntries(Object.entries(r.args[1].modifiers).map(([k, f]) => [k, times.map((t) => f(String(t)))])) }));
    const page = made.map((e) => ({ tag: e.tag, id: e.id, className: e.className, style: e.style, attrs: e.attrs, html: e.html }));
    return { page, motion, overlay: made.some((e) => e.id === "overlay") };
  };
  const all = "blobs skyline dust vignette scanlines grain";
  const a = run(all, 12345), b = run(all, 12345), c = run(all, 999);
  assert.ok(a.motion.length >= 60, "every pool, mote, skyline row, window and the grain is driven");
  assert.deepEqual(a, b, "the same seed draws the same page and the same motion");
  assert.notDeepEqual(a.page, c.page, "another video's seed lays its layers out its own way");
  // Grain holds still within one step (1/12 s) and jumps between steps.
  const grain = a.motion.find((m) => a.page[+m.target.slice(1)].className === "grain").at.x;   // times reversed: [.., 1.5, 1.01, 1, 0.04, 0]
  assert.equal(grain[6], grain[5], "1 s and 1.01 s are the same grain step");
  assert.notEqual(grain[4], grain[5], "1.5 s is a new grain step");
  // Over-the-picture layers exist only when a theme names one, so other themes' pages are unchanged.
  assert.equal(run("stars glow", 1).overlay, false);
  assert.equal(a.overlay, true);
  assert.throws(() => run("rain", 1), /unknown --ambient rain: .*skyline, grain, scanlines or vignette/);
});

test("critic plan: presets, precedence, a decision video's defaults, and caps validated", async () => {
  const { reviewPlan, PRESETS } = await import("../bin/lib.mjs");
  const local = mkdtempSync(join(tmpdir(), "kx-test-"));
  process.env.SHIPSHOW_LOCAL = local;
  try {
    const plan = (cfg, argv = []) => reviewPlan({ title: "t", ...cfg }, argv);
    assert.equal(plan({}).preset, "standard");
    assert.equal(plan({}).rounds, PRESETS.standard.rounds);
    // A decision video defaults to quick and always gets critic-decision, which is also a floor.
    const d = plan({ kind: "decision" });
    assert.equal(d.preset, "quick");
    assert.ok(d.critics.includes("critic-decision"));
    assert.deepEqual(d.floor, ["critic-accuracy", "critic-decision"]);
    // An essay is reviewed like a feature video, with its engagement critic always in the list but not on the floor.
    const e = plan({ kind: "essay", review: { preset: "quick" } });
    assert.equal(plan({ kind: "essay" }).preset, "standard");
    assert.ok(e.critics.includes("critic-engagement"));
    assert.deepEqual(e.floor, ["critic-accuracy"]);
    assert.ok(!plan({ kind: "essay" }, ["--critics", "critic-sync"]).critics.includes("critic-engagement"));
    // local/config.json < video.json < flags
    writeFileSync(join(local, "config.json"), JSON.stringify({ review: { preset: "thorough", rounds: 3 } }));
    assert.equal(plan({}).preset, "thorough");
    assert.equal(plan({}).rounds, 3);
    assert.equal(plan({ review: { rounds: 2 } }).rounds, 2);
    assert.equal(plan({ review: { rounds: 2 } }, ["--rounds", "1"]).rounds, 1);
    assert.equal(plan({}, ["--preset", "quick"]).preset, "quick");
    assert.equal(plan({}, ["--final", "none"]).final, null);
    assert.deepEqual(plan({}, ["--critics", "critic-accuracy,critic-sync"]).critics, ["critic-accuracy", "critic-sync"]);
    // No list removes the floor: accuracy always runs, and a decision video's decision critic.
    assert.deepEqual(plan({}, ["--critics", "critic-sync"]).critics, ["critic-accuracy", "critic-sync"]);
    assert.deepEqual(plan({ kind: "decision" }, ["--critics", "critic-sync"]).critics, ["critic-accuracy", "critic-sync", "critic-decision"]);
    // A more specific preset resets less specific dials; a dial beside it still applies.
    assert.equal(plan({ review: { preset: "quick" } }).rounds, 1);
    assert.equal(plan({ review: { preset: "quick", rounds: 2 } }).rounds, 2);
    assert.equal(plan({}, ["--preset", "standard"]).rounds, PRESETS.standard.rounds);
    // More rounds never cost less.
    assert.ok(plan({}, ["--rounds", "4"]).estimate.worst > plan({}, ["--rounds", "1"]).estimate.worst);
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
  // Bad dials stop with a reason rather than being ignored.
  const bad = (args) => spawnSync(process.execPath, [join(REPO, "bin", "critics.mjs"), join(REPO, "videos", "how-it-works"), ...args], { encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: mkdtempSync(join(tmpdir(), "kx-test-")) } });
  assert.match(bad(["--rounds", "0"]).stderr, /rounds is 0/);
  assert.match(bad(["--until", "everything"]).stderr, /until is "everything"/);
  assert.match(bad(["--critics", "critic-vibes"]).stderr, /critic-vibes/);
  const typo = mkdtempSync(join(tmpdir(), "kx-test-"));
  writeFileSync(join(typo, "video.json"), JSON.stringify({ kind: "decison" }));
  assert.match(spawnSync(process.execPath, [join(REPO, "bin", "critics.mjs"), typo], { encoding: "utf8" }).stderr, /kind is "decison"/);
});

test("importance: the builder's call picks the preset; a person's explicit preset or flag beats it", async () => {
  const { reviewPlan, IMPORTANCE } = await import("../bin/lib.mjs");
  const local = mkdtempSync(join(tmpdir(), "kx-test-"));
  process.env.SHIPSHOW_LOCAL = local;
  try {
    const plan = (cfg, argv = []) => reviewPlan({ title: "t", ...cfg }, argv);
    for (const [level, preset] of Object.entries(IMPORTANCE)) assert.equal(plan({ importance: level }).preset, preset);
    assert.equal(plan({ importance: "high" }).presetFrom, "importance");
    // Thorough is three rounds and re-runs only critics that failed (the owner, 2026-10-27: 22 critics on one revision).
    assert.equal(plan({ importance: "high" }).rounds, 3);
    assert.equal(plan({ importance: "high" }).rerun, "failed");
    // The token estimate grows with the video: a ten minute video's first round costs more than a 70 second one's,
    // and lands near what eth-is-false measured (about 800k for seven critics; the eleventh critic adds about a ninth, 2026-11-30).
    const short = reviewPlan({ title: "t", importance: "high" }, [], 70).estimate.firstRoundTokens;
    const long = reviewPlan({ title: "t", importance: "high" }, [], 605).estimate.firstRoundTokens;
    assert.ok(long > short * 1.5, `${long}k for ten minutes against ${short}k for 70 s`);
    assert.ok(long > 650 && long < 1050, `a ten minute first round: ${long}k`);
    // Beats a person's general default...
    writeFileSync(join(local, "config.json"), JSON.stringify({ review: { preset: "quick" } }));
    assert.equal(plan({ importance: "high" }).preset, "thorough");
    // ...but not a preset set on the video, or a flag in the moment.
    assert.equal(plan({ importance: "high", review: { preset: "standard" } }).preset, "standard");
    assert.equal(plan({ importance: "high" }, ["--preset", "quick"]).preset, "quick");
    // A decision video judged low still gets its decision critic.
    assert.ok(plan({ kind: "decision", importance: "low" }).critics.includes("critic-decision"));
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
  const bad = mkdtempSync(join(tmpdir(), "kx-test-"));
  writeFileSync(join(bad, "video.json"), JSON.stringify({ importance: "urgent" }));
  assert.match(spawnSync(process.execPath, [join(REPO, "bin", "critics.mjs"), bad], { encoding: "utf8" }).stderr, /importance is "urgent"/);
});

test("syllables: rough but steady, so pace is judged by ear, not by word length", async () => {
  const { syllables } = await import("../bin/lib.mjs");
  assert.deepEqual(["each", "pull", "request", "understanding", "the", "make", "voice", "API"].map(syllables), [1, 1, 2, 4, 1, 1, 1, 2]);
  const per = (s) => s.split(" ").reduce((a, w) => a + syllables(w), 0) / s.split(" ").length;
  assert.ok(per("Each pull request waits on you") < per("Oversight and understanding of abstractions"));
});

test("music bed: lower under the voice than in the gaps, and silent where it fades out", async () => {
  const { musicBed } = await import("../bin/lib.mjs");
  const dir = mkdtempSync(join(tmpdir(), "kx-test-"));
  // A steady stereo tone, 48 kHz, 2 s, looped to 6 s.
  const rate = 48000, n = rate * 2, tone = new Int16Array(n * 2);
  for (let i = 0; i < n; i++) tone[i * 2] = tone[i * 2 + 1] = Math.round(12000 * Math.sin((i / rate) * 2 * Math.PI * 220));
  writeWav(join(dir, "tone.wav"), { rate, channels: 2, samples: tone });
  const timing = { total: 6, scenes: [{ id: "a", start: 0, duration: 6, sentences: [{ text: "x", start: 3, duration: 1.5 }] }] };
  assert.equal(musicBed(dir, { file: "tone.wav", volume: 0.5, duck: 0.2 }, timing), true);
  const out = readWav(join(dir, "assets", "music.wav")).samples;
  const peak = (a, b) => { let m = 0; for (let f = Math.floor(a * rate); f < b * rate; f++) m = Math.max(m, Math.abs(out[f * 2])); return m; };
  const gap = peak(1.5, 2), speech = peak(3.5, 4);
  assert.ok(speech < gap * 0.3, `under speech ${speech} should be about a fifth of the gap ${gap}`);
  assert.ok(gap > 12000 * 0.5 * 0.9, "the gap plays at its volume");
  assert.ok(peak(5.99, 6) < gap * 0.01, "faded out at the end");
  assert.equal(musicBed(dir, { file: "missing.wav" }, timing), false);
});

test("music: a local/ path is found in the person's local layer, so a worktree or another repo gets its beds (D75)", async () => {
  const { musicFile } = await import("../bin/lib.mjs");
  const local = mkdtempSync(join(tmpdir(), "kx-local-")), dir = mkdtempSync(join(tmpdir(), "kx-test-"));
  mkdirSync(join(local, "music", "qwen"), { recursive: true });
  writeFileSync(join(local, "music", "qwen", "bed.wav"), "");
  const was = process.env.SHIPSHOW_LOCAL;
  process.env.SHIPSHOW_LOCAL = local;
  try {
    assert.equal(musicFile(dir, "local/music/qwen/bed.wav"), join(local, "music", "qwen", "bed.wav"));
    assert.equal(musicFile(dir, "local/music/qwen/gone.wav"), undefined);
    writeFileSync(join(dir, "own.wav"), "");
    assert.equal(musicFile(dir, "own.wav"), join(dir, "own.wav"), "a file beside the video still comes first");
  } finally {
    if (was === undefined) delete process.env.SHIPSHOW_LOCAL; else process.env.SHIPSHOW_LOCAL = was;
  }
});

// The omnivoice engine. The model itself needs a Mac and about 2 GB, so a fake worker stands in for
// bin/omnivoice.py: it writes a one-second tone per job and records the job file it was given.
const fakeLocal = () => {
  const local = mkdtempSync(join(tmpdir(), "kx-local-"));
  mkdirSync(join(local, "voices"));
  writeFileSync(join(local, "voices", "mine.wav"), "not really audio");
  writeFileSync(join(local, "voices", "mine.txt"), " The words in the clip. \n");
  return local;
};
const fakeWorker = () => {
  const path = join(mkdtempSync(join(tmpdir(), "kx-py-")), "python");
  writeFileSync(path, `#!${process.execPath}
import { appendFileSync, readFileSync, writeFileSync } from "node:fs";
import { writeWav } from ${JSON.stringify(join(REPO, "bin", "lib.mjs"))};
const spec = JSON.parse(readFileSync(process.argv[3], "utf8"));
appendFileSync(process.argv[3] + ".log", JSON.stringify(spec) + "\\n");
// Like drama.py: each take's key is written as soon as the take is kept.
for (const j of spec.jobs) {
  writeWav(j.wav, { rate: 24000, channels: 1, samples: new Int16Array(24000) });
  if (j.keyFile) writeFileSync(j.keyFile, j.key);
}
`, { mode: 0o755 });
  return path;
};
const voiceRun = (dir, local, py, ...args) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, ...args], {
  encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, HYPERFRAMES_PYTHON: py },
});
const newVideo = () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  return dir;
};

test("an omnivoice voice is a clone in local/voices or a built-in, and a replaced clip is a new voice", async () => {
  const { omniVoice, OMNI } = await import("../bin/lib.mjs?omni=1");
  const local = fakeLocal();
  process.env.SHIPSHOW_LOCAL = local;
  try {
    const clone = omniVoice("mine");
    assert.equal(clone.text, "The words in the clip.");
    assert.match(clone.identity, /^mine@[0-9a-f]{16}$/);
    writeFileSync(join(local, "voices", "mine.wav"), "another recording");
    assert.notEqual(omniVoice("mine").identity, clone.identity);
    assert.equal(omniVoice("caro_davy").identity, `caro_davy@${OMNI.voicesRevision}`);
    assert.equal(omniVoice("af_heart"), undefined, "a Kokoro voice is not an omnivoice one");
  } finally {
    delete process.env.SHIPSHOW_LOCAL;
  }
});

test("omnivoice voices only the stale sentences, and a different voice or speed voices them again", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const jobsOf = () => readFileSync(join(dir, "assets", "omnivoice-jobs.json.log"), "utf8").trim().split("\n").map((l) => JSON.parse(l));

  let r = voiceRun(dir, local, py, "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  assert.equal(jobsOf().length, 1);
  assert.equal(jobsOf()[0].jobs.length, 4, "the template has four sentences");
  assert.equal(jobsOf()[0].voice.name, "caro_davy", "the template's Kokoro voice gives way to the engine's default");
  assert.equal(JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")).engine, "omnivoice");

  r = voiceRun(dir, local, py, "--engine", "omnivoice");
  assert.match(r.stdout, /every sentence already voiced/);
  assert.equal(jobsOf().length, 1, "nothing went to the worker");

  r = voiceRun(dir, local, py, "--engine", "omnivoice", "--voice", "mine");
  const clone = jobsOf()[1];
  assert.equal(clone.jobs.length, 4, "a new voice re-voices every take");
  assert.equal(clone.voice.text, "The words in the clip.");
  assert.match(clone.voice.wav, /mine\.wav$/);

  voiceRun(dir, local, py, "--engine", "omnivoice", "--voice", "mine", "--speed", "1.1");
  assert.equal(jobsOf()[2].jobs.length, 4, "a new speed re-voices every take");
  assert.equal(jobsOf()[2].speed, 1.1);
});

test("omnivoice says what to do about a voice it does not have and a speed outside its range", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  let r = voiceRun(dir, local, py, "--engine", "omnivoice", "--voice", "nobody");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /no omnivoice voice "nobody".*caro_davy.*yours \(local\/voices\/\) are mine/s);
  // The documented route: engine set in video.json, on a template that names a Kokoro voice.
  const own = newVideo();
  const cfg = JSON.parse(readFileSync(join(own, "video.json"), "utf8"));
  writeFileSync(join(own, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice" }));
  r = voiceRun(own, local, py);
  assert.equal(r.status, 0, r.stderr);
  assert.equal(JSON.parse(readFileSync(join(own, "assets", "omnivoice-jobs.json.log"), "utf8").trim()).voice.name, "caro_davy");
  writeFileSync(join(own, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice", voice: "carro_davy" }));
  r = voiceRun(own, local, py);
  assert.notEqual(r.status, 0, "a typo in an omnivoice voice name is not swapped for the default");
  assert.match(r.stderr, /no omnivoice voice "carro_davy"/);
  r = voiceRun(dir, local, py, "--engine", "omnivoice", "--speed", "1.5");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /speed 1\.5 is outside 1 to 1\.3/);
  r = voiceRun(dir, local, py, "--engine", "mystery");
  assert.match(r.stderr, /engine is "mystery"; it takes kokoro, omnivoice or drama/);
});

// The drama engine (Fish Audio Drama 3, DESIGN D55). The same fake worker stands in for bin/drama.py, from its own venv.
const dramaRun = (dir, local, py, ...args) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama", ...args], {
  encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, HYPERFRAMES_PYTHON: "/nonexistent" },
});

test("drama is told the stage directions, a line at a time, and the captions and other engines never see them", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  writeFileSync(join(dir, "script", "01-intro.txt"), "[dry, matter-of-fact] Programmers said the same about compilers. Like animals.\n[playful] It was fine. [laughs]\n");
  writeFileSync(join(dir, "script", "02-idea.txt"), "One more. [sigh. then, quietly] Really.\n");
  const jobsOf = () => readFileSync(join(dir, "assets", "drama-jobs.json.log"), "utf8").trim().split("\n").map((l) => JSON.parse(l));

  let r = dramaRun(dir, local, py, "--voice", "mine");
  assert.equal(r.status, 0, r.stderr);
  const [first] = jobsOf();
  assert.deepEqual(first.jobs.map((j) => j.text), [
    "[dry, matter-of-fact] Programmers said the same about compilers. Like animals.",
    "[playful] It was fine. [laughs]",
    "One more. [sigh. then, quietly] Really.",
  ], "one take per line, each with its directions where they stand; a full stop inside a direction ends no sentence");
  assert.deepEqual(first.jobs.map((j) => j.plain), ["Programmers said the same about compilers. Like animals.", "It was fine.", "One more. Really."]);
  // Each line names the take before it, across scenes, and the video's first take (D83); the first line names neither.
  const wavs = first.jobs.map((j) => j.wav);
  assert.deepEqual(first.jobs.map((j) => [j.after, j.anchor]), [[null, null], [wavs[0], wavs[0]], [wavs[1], wavs[0]]]);
  assert.equal(first.voice.text, "The words in the clip.");
  assert.equal(first.model.repo, "mlx-community/fish-audio-drama-3-4bit");
  const timing = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8"));
  assert.equal(timing.engine, "drama");
  const shown = timing.scenes.flatMap((s) => s.sentences.map((x) => x.text));
  assert.deepEqual(shown, ["Programmers said the same about compilers.", "Like animals.", "It was fine.", "One more.", "Really."]);
  assert.ok(shown.every((t) => !t.includes("[")), "no direction reaches a caption");

  // A direction is part of the line as told: changing it voices that line and the following line that hears it again.
  writeFileSync(join(dir, "script", "01-intro.txt"), "[dry, matter-of-fact] Programmers said the same about compilers. Like animals.\n[deadpan] It was fine. [laughs]\n");
  r = dramaRun(dir, local, py, "--voice", "mine");
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(jobsOf()[1].jobs.map((j) => j.text), ["[deadpan] It was fine. [laughs]", "One more. [sigh. then, quietly] Really."]);
  assert.deepEqual(jobsOf()[1].jobs.map((j) => [j.after, j.anchor]), [[wavs[0], wavs[0]], [wavs[1], wavs[0]]], "the changed line and its following line still name the takes they hear");

  // OmniVoice, given the same script, is told the words only.
  r = voiceRun(dir, local, py, "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  const omni = JSON.parse(readFileSync(join(dir, "assets", "omnivoice-jobs.json.log"), "utf8").trim().split("\n")[0]);
  assert.ok(omni.jobs.every((j) => !j.text.includes("[")), omni.jobs.map((j) => j.text).join(" | "));
});

test("drama takes a speed it was tested at and says how to set it up", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  let r = dramaRun(dir, local, py, "--speed", "1.7");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /speed 1\.7 is outside 0\.8 to 1\.5, the range drama was tested at/);
  r = dramaRun(dir, local, "/nonexistent/python");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /npm run setup:drama/);
  r = spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama"], {
    encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, SHIPSHOW_DRAMA_MODEL: "/models/drama3" },
  });
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(JSON.parse(readFileSync(join(dir, "assets", "drama-jobs.json.log"), "utf8").trim().split("\n").at(-1)).model, { path: "/models/drama3" });
});

test("drama cache keys follow the selected model and the takes each line hears", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const script = join(dir, "script", "01-intro.txt");
  writeFileSync(script, "Alpha line.\nBeta line.\nGamma line.\n");
  writeFileSync(join(dir, "script", "02-idea.txt"), "");
  const runModel = (model) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama"], {
    encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, SHIPSHOW_DRAMA_MODEL: model, SHIPSHOW_TAKES_CACHE: "off" },
  });
  const jobsOf = () => readFileSync(join(dir, "assets", "drama-jobs.json.log"), "utf8").trim().split("\n").map((line) => JSON.parse(line));

  let r = runModel("/models/drama-a");
  assert.equal(r.status, 0, r.stderr);
  const first = jobsOf()[0];
  assert.equal(first.jobs.length, 3);

  r = runModel("/models/drama-b");
  assert.equal(r.status, 0, r.stderr);
  const afterSwitch = jobsOf();
  const switched = afterSwitch.length > 1 ? afterSwitch.at(-1) : null;
  const modelChangeJobs = switched?.jobs.length ?? 0;
  const modelSelection = switched?.model ?? null;

  writeFileSync(script, "Alpha line.\nInserted line.\nBeta line.\nGamma line.\n");
  r = runModel("/models/drama-b");
  assert.equal(r.status, 0, r.stderr);
  const afterInsert = jobsOf();
  const inserted = afterInsert.length > afterSwitch.length ? afterInsert.at(-1) : null;
  assert.deepEqual({ modelChangeJobs, modelSelection, inserted: inserted?.jobs.map((job) => job.plain) ?? [] }, {
    modelChangeJobs: 3,
    modelSelection: { path: "/models/drama-b" },
    inserted: ["Inserted line.", "Beta line.", "Gamma line."],
  }, "a model change stales every take, and an inserted line stales every following take that hears a changed predecessor");
});

test("stage directions are cut from what is shown and kept with the sentence they stand in", async () => {
  const { directedSentences, withoutDirections, lineRuns } = await import("../bin/lib.mjs");
  assert.equal(withoutDirections("Hello [sarcastic] world , ok."), "Hello world, ok.");
  assert.deepEqual(directedSentences("[deadpan] Like animals. It was fine. [laughs]\nWait. [long pause. then dry] Fortran?"), [
    { text: "Like animals.", directed: "[deadpan] Like animals." },
    { text: "It was fine.", directed: "It was fine. [laughs]" },
    { text: "Wait.", directed: "Wait." },
    { text: "Fortran?", directed: "[long pause. then dry] Fortran?" },
  ]);
  // Lines that do not each end a sentence are one paragraph, as before.
  assert.deepEqual(directedSentences("One line that\nruns on. Then.").map((s) => s.text), ["One line that runs on.", "Then."]);
  const text = "[dry] A b. C d.\nE f. [sighs]";
  assert.deepEqual(lineRuns(text, directedSentences(text).map((s) => s.text)), { runs: [[0, 1], [2]], byLine: true });
});

test("new scaffolds a folder that holds only the working agent's brief, and keeps the brief", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "decision");
  mkdirSync(dir);
  writeFileSync(join(dir, "brief.md"), "the call\n");
  const r = spawnSync(process.execPath, [join(REPO, "bin", "new.mjs"), dir], { encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  assert.equal(readFileSync(join(dir, "brief.md"), "utf8"), "the call\n");
  assert.ok(existsSync(join(dir, "video.json")));
  const again = spawnSync(process.execPath, [join(REPO, "bin", "new.mjs"), dir], { encoding: "utf8" });
  assert.notEqual(again.status, 0, "a folder with a video in it is never overwritten");
});

test("usage counts each API call once, and sums the session with its subagents", async () => {
  const { readSession } = await import("../bin/usage.mjs");
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const line = (id, u, ts) => JSON.stringify({ type: "assistant", timestamp: ts, message: { id, model: "m", usage: u } });
  const u = (i, o, w, r) => ({ input_tokens: i, output_tokens: o, cache_creation_input_tokens: w, cache_read_input_tokens: r });
  // msg_a is streamed over two lines: the second, with the final output count, is the one that counts.
  writeFileSync(join(root, "s.jsonl"), [
    line("msg_a", u(2, 10, 100, 0), "2026-10-17T10:00:00Z"),
    line("msg_a", u(2, 50, 100, 0), "2026-10-17T10:00:01Z"),
    line("msg_b", u(1, 5, 0, 300), "2026-10-17T10:00:10Z"),
    "not json",
  ].join("\n"));
  mkdirSync(join(root, "s", "subagents"), { recursive: true });
  writeFileSync(join(root, "s", "subagents", "agent-abc123456.jsonl"), line("msg_c", u(3, 7, 0, 40), "2026-10-17T10:00:05Z"));
  const [main, sub] = readSession(join(root, "s.jsonl"));
  assert.deepEqual([main.calls, main.output, main.cacheWrite, main.cacheRead], [2, 55, 100, 300]);
  assert.equal(main.peakContext, 301);
  assert.equal(main.lastContext, 301);
  assert.deepEqual([sub.name, sub.calls, sub.output, sub.peakContext], ["abc12345", 1, 7, 43]);
});

// Counts that appear in the docs are read from the tree, so a doc that quotes one goes stale loudly.
function treeFacts() {
  const names = readdirSync(join(REPO, "skills")).filter((n) => existsSync(join(REPO, "skills", n, "SKILL.md")));
  let chars = 0, longest = 0;
  for (const n of names) {
    const text = readFileSync(join(REPO, "skills", n, "SKILL.md"), "utf8");
    const m = text.match(/^description:\s*>?\s*\n((?:  .*\n)+)/m);
    chars += n.length + (m ? m[1].split("\n").map((l) => l.trim()).filter(Boolean).join(" ").length : 0);
    longest = Math.max(longest, text.split("\n").length - 1);
  }
  const critics = names.filter((n) => n.startsWith("critic-") && n !== "critic-loop");
  const tests = (readFileSync(join(REPO, "test", "pipeline.test.mjs"), "utf8").match(/^test\(/gm) || []).length;
  const word = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"][critics.length];
  return { names, critics, chars, longest, tests, word };
}

test("the docs rule holds: both docs have content, every skill is listed, every critic is drawn, the counts they quote are true, and the plugin names match", () => {
  const read = (f) => readFileSync(join(REPO, f), "utf8");
  const agents = read("AGENTS.md");
  assert.match(agents, /^## Docs that stay current$/m, "AGENTS.md lost its 'Docs that stay current' section");
  const docs = {};
  for (const f of ["docs/PRD.md", "docs/DESIGN.md"]) {
    assert.ok(existsSync(join(REPO, f)), `${f} is missing`);
    docs[f] = read(f);
    assert.ok(docs[f].length > 2000, `${f} is nearly empty`);
    assert.ok(agents.includes(f), `AGENTS.md does not name ${f}`);
  }
  const reviewed = docs["docs/PRD.md"].match(/^Last reviewed: (\d{4}-\d{2}-\d{2})/m);
  assert.ok(reviewed, "docs/PRD.md has no 'Last reviewed' date");
  const lastEdit = spawnSync("git", ["log", "-1", "--format=%cs", "--", "docs/PRD.md"], { cwd: REPO, encoding: "utf8" }).stdout.trim();
  if (lastEdit) assert.ok(reviewed[1] >= lastEdit, `docs/PRD.md was last changed ${lastEdit} but says "Last reviewed: ${reviewed[1]}": bump the date when you review it`);
  const { names, critics, chars, longest, tests, word } = treeFacts();
  const rows = agents.split("\n").filter((l) => l.startsWith("|"));
  const inTable = (n) => rows.some((l) => l.includes("`" + n + "`"));
  assert.deepEqual(names.filter((n) => !inTable(n)), [], "skills missing from the AGENTS.md skills table");
  assert.deepEqual(names.filter((n) => !docs["docs/PRD.md"].includes(n)), [], "skills missing from docs/PRD.md");
  const svg = read("docs/assets/critics.svg").toLowerCase();
  assert.deepEqual(critics.filter((c) => !svg.includes(`>${c.slice(7)}<`)), [], "critics missing from docs/assets/critics.svg");
  // the numbers the docs quote must be the tree's numbers, as whole numbers ("longest 142" does not satisfy "1420")
  const has = (doc, phrase) => new RegExp(`(?<!\\d)(?<!\\d,)(?<!\\d\\.)${phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\d[\d,]*/g, (n) => n)}(?!,?\\d)(?!\\.\\d)`).test(doc);
  const budget = `${names.length} skills, ${chars.toLocaleString("en-US")} characters`;
  assert.ok(has(docs["docs/PRD.md"], budget), `docs/PRD.md (N6) must say "${budget}"`);
  assert.ok(has(docs["docs/DESIGN.md"], budget), `docs/DESIGN.md (D13) must say "${budget}"`);
  assert.ok(has(docs["docs/PRD.md"], `longest SKILL.md ${longest} lines`), `docs/PRD.md (N6) must say "longest SKILL.md ${longest} lines"`);
  assert.ok(has(docs["docs/DESIGN.md"], `longest ${longest}`), `docs/DESIGN.md (D13) must say "longest ${longest}"`);
  assert.ok(has(docs["docs/PRD.md"], `${tests} tests`), `docs/PRD.md (N9) must say "${tests} tests"`);
  assert.ok(docs["docs/PRD.md"].includes(`Nine critics`.replace("Nine", word[0].toUpperCase() + word.slice(1))), `docs/PRD.md (F12) must say "${word[0].toUpperCase() + word.slice(1)} critics"`);
  assert.ok(docs["docs/DESIGN.md"].includes(`${word} critics`) || docs["docs/DESIGN.md"].includes(`${word[0].toUpperCase() + word.slice(1)} critics`), `docs/DESIGN.md must say "${word} critics"`);
  const plugin = JSON.parse(read(".claude-plugin/plugin.json"));
  const market = JSON.parse(read(".claude-plugin/marketplace.json"));
  assert.equal(plugin.name, "shipshow");
  assert.equal(market.plugins[0].name, plugin.name, "the marketplace entry and plugin.json names differ");
  assert.equal(plugin.version, undefined, "plugin.json must not set a version: the commit SHA versions the plugin (DESIGN D13)");
  assert.ok(existsSync(join(REPO, "agents", "critic.md")));
  assert.match(plugin.description, new RegExp(`${word} adversarial critics`), "plugin.json's description must name the critic count");
});

test("in CI, a change to code, skills, tests, the plugin, CI, dependencies, the sample or the agent docs comes with a substantive docs change, or 'docs: no change - <reason>'", { skip: !process.env.GITHUB_BASE_REF && "only checked on a pull request in CI" }, () => {
  const base = `origin/${process.env.GITHUB_BASE_REF}`;
  const git = (...a) => spawnSync("git", a, { cwd: REPO, encoding: "utf8" });
  const diff = git("diff", "--name-only", `${base}...HEAD`);
  if (diff.status !== 0) return; // no history to compare against: do not fail on a shallow checkout
  const files = diff.stdout.split("\n").filter(Boolean);
  const watched = (f) => /^(bin|kit|template|skills|agents|themes|test|sample_application|\.claude-plugin|\.github)\//.test(f) || ["package.json", "package-lock.json", "requirements.txt", "README.md", "AGENTS.md", "CLAUDE.md"].includes(f);
  if (!files.some(watched)) return;
  // a docs change counts when it adds at least 40 characters of text: a punctuation edit or a date bump does not
  const hunk = git("diff", "-U0", `${base}...HEAD`, "--", "docs/PRD.md", "docs/DESIGN.md").stdout;
  const added = hunk.split("\n").filter((l) => /^\+[^+]/.test(l) && !/^\+Last reviewed:/.test(l)).map((l) => l.slice(1).replace(/\s+/g, "")).join("");
  const lastCommit = git("log", "--no-merges", "-1", "--format=%B").stdout; // the checkout is a merge commit, which says nothing
  const override = `${process.env.PR_TITLE || ""}\n${lastCommit}`.match(/^docs: no change - \S.{9,}/m);
  assert.ok(added.length >= 40 || override, "code, skills, tests, the plugin or the agent docs changed but docs/PRD.md and docs/DESIGN.md got no substantive change (under 40 characters of added text, or only the 'Last reviewed' date). Update them, or put 'docs: no change - <reason, at least ten characters>' in the PR title or the last non-merge commit message");
});

test("the plugin validates with exactly one warning, the deliberate missing version", { skip: spawnSync("claude", ["--version"], { encoding: "utf8" }).status !== 0 && "the claude CLI is not on PATH" }, () => {
  const r = spawnSync("claude", ["plugin", "validate", ".", "--json"], { cwd: REPO, encoding: "utf8" });
  const report = JSON.parse(r.stdout);
  assert.equal(report.success, true, r.stdout.slice(0, 400));
  const messages = [...(report.manifest?.warnings || []), ...(report.manifest?.errors || [])].map((w) => String(w.message || w));
  assert.deepEqual(messages.filter((m) => !/version/i.test(m)), [], "the plugin has a warning other than the missing version");
  assert.equal(report.manifest?.errors?.length || 0, 0);
});


test("check-excerpt: real lines pass, and every way of faking them fails", async () => {
  const { checkExcerpt, parseRanges } = await import("../skills/critic-grounding/scripts/excerpt.mjs");
  const src = ["@login_required", "def add(doc):", "    if not search:", "        return", "", "    payload = {}", "    for f in fields:", "        payload[f] = 1", "    return payload", "", "def stub():", "    ...", ""].join("\n");
  const check = (ex, r, o) => checkExcerpt(src, ex, parseRanges(r), o);
  assert.equal(check("def add(doc):\n    if not search:\n        return\n", "2-4").ok, true);
  assert.equal(check("    payload = {}\n    for f in fields:\n", "6-7").ok, true);
  // a genuine excerpt that spans a blank line passes, whether or not the blank line is shown
  assert.equal(check("        return\n\n    payload = {}\n", "4-6").ok, true);
  assert.equal(check("        return\n    payload = {}\n", "4-6").ok, true);
  // a splice of non-adjacent lines, a changed token, and a dedent are all rejected
  assert.match(check("    payload = {}\n    payload[f] = 1\n", "6-8").problems[0], /not consecutive/);
  assert.match(check("    payload = []\n", "6-6").problems[0], /not consecutive/);
  assert.match(check("def add(doc):\nif not search:\n    return\n", "2-4").problems[0], /not consecutive/);
  // a stated range that is wrong, and a segment that matches in two places
  assert.match(check("    payload = {}\n", "5-5").problems[0], /stated range 5-5 but the text is at 6-6/);
  assert.match(check("    return payload\n", "4-4").problems[0], /stated range 4-4 but the text is at 9-9/);
  assert.equal(check("        return\n", "4-4").ok, true);
  // out of order
  assert.match(check("    return payload\n…\n    payload = {}\n", "9-9,6-6").problems[0], /out of order/);
  // nothing checked is a failure, and so are missing or mismatched ranges
  assert.match(check("", "1-1").problems[0], /empty/);
  assert.match(check("…\n…\n", "1-1").problems[0], /empty/);
  assert.match(checkExcerpt(src, "    payload = {}\n", null).problems[0], /--ranges is required/);
  assert.match(check("    payload = {}\n…\n    return payload\n", "6-6").problems[0], /2 segment/);
  // a literal `...` line is source text; only … is a marker unless asked
  assert.equal(check("def stub():\n    ...\n", "11-12").ok, true);
  assert.equal(check("def stub():\n    ...\n", "11-11,12-12", { asciiMarkers: true }).ok, false);
  // a gap is listed and flagged for a guard or an early exit, with a preview to read
  const g = check("def add(doc):\n    …\n    payload = {}\n", "2-2,6-6").gaps[0];
  assert.deepEqual([g.from, g.to, g.lines], [3, 5, 2]);
  assert.ok(["if", "not", "return"].every((f) => g.flags.includes(f)));
  assert.equal(g.preview[0], "if not search:");
  // a leading marker lists everything before the first segment, and a decorator is flagged
  const lead = check("…\n    payload = {}\n", "6-6");
  assert.equal(lead.ok, true);
  assert.ok(lead.gaps[0].flags.includes("@decorator"));
  assert.deepEqual(parseRanges("4, 6-7"), [[4, 4], [6, 7]]);
  assert.throws(() => parseRanges("4-"), /bad range/);
  // CRLF and a byte-order mark are not differences
  assert.equal(checkExcerpt("﻿a = 1\r\nb = 2\r\n", "a = 1\nb = 2\n", [[1, 2]]).ok, true);
  // a statement shown inside a block it is not in: segments are checked against each other, not only each alone
  const nest = "def f(x):\n    if x:\n        a()\n    b()\n    return 1\n";
  assert.equal(checkExcerpt(nest, "if x:\n    …\nb()\n", [[2, 2], [4, 4]]).ok, true, "the same depth as the source passes");
  assert.match(checkExcerpt(nest, "if x:\n    …\n    b()\n", [[2, 2], [4, 4]]).problems[0], /indented differently/);
  assert.equal(checkExcerpt(nest, "    if x:\n        …\n    b()\n", [[2, 2], [4, 4]]).ok, true, "a uniform shift is fine");
  // a source that itself holds a marker-shaped line: warned, and a custom marker lets it be shown
  const odd = "a = 1\n# …\nb = 2\n";
  assert.equal(checkExcerpt(odd, "a = 1\n# …\nb = 2\n", [[1, 3]]).ok, false);
  assert.match(checkExcerpt(odd, "a = 1\n# …\nb = 2\n", [[1, 3]]).warnings[0], /marker-shaped/);
  assert.equal(checkExcerpt(odd, "a = 1\n# …\nb = 2\n", [[1, 3]], { marker: "[omitted]" }).ok, true);
  assert.equal(checkExcerpt(odd, "a = 1\n[omitted]\nb = 2\n", [[1, 1], [3, 3]], { marker: "[omitted]" }).ok, true);
  // a large source is handled; a huge excerpt is refused with a message; neither crashes
  const big = Array.from({ length: 200000 }, (_, i) => `x${i % 7} = ${i}`).join("\n");
  const t0 = Date.now();
  assert.equal(checkExcerpt(big, "x3 = 100003\nx4 = 100004\n", [[100004, 100005]]).ok, false); // 100003 % 7 is not 3
  assert.equal(checkExcerpt(big, "x0 = 0\nx1 = 1\n", [[1, 2]]).ok, true);
  assert.ok(Date.now() - t0 < 3000, "a 200,000-line source took too long");
  assert.match(checkExcerpt(big, big, [[1, 200000]]).problems[0], /more than 5000 lines/);
});

test("check-excerpt CLI: runs from a path with a space or a symlink, and never exits 0 silently", () => {
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const script = join(REPO, "skills", "critic-grounding", "scripts", "check-excerpt.mjs");
  const scripts = join(REPO, "skills", "critic-grounding", "scripts");
  mkdirSync(join(root, "sp ace"));
  cpSync(scripts, join(root, "sp ace"), { recursive: true });
  mkdirSync(join(root, "real"));
  cpSync(scripts, join(root, "real"), { recursive: true });
  symlinkSync(join(root, "real"), join(root, "link"));
  writeFileSync(join(root, "s.py"), "a = 1\nb = 2\n");
  writeFileSync(join(root, "ok.txt"), "a = 1\nb = 2\n");
  writeFileSync(join(root, "bad.txt"), "a = 1\nb = 3\n");
  const run = (bin, ...args) => spawnSync(process.execPath, [bin, ...args], { encoding: "utf8" });
  for (const bin of [script, join(root, "sp ace", "check-excerpt.mjs"), join(root, "link", "check-excerpt.mjs")]) {
    const ok = run(bin, join(root, "s.py"), join(root, "ok.txt"), "--ranges", "1-2");
    assert.equal(ok.status, 0, bin);
    assert.equal(JSON.parse(ok.stdout).ok, true, bin);
    const bad = run(bin, join(root, "s.py"), join(root, "bad.txt"), "--ranges", "1-2");
    assert.equal(bad.status, 1, bin);
    assert.equal(JSON.parse(bad.stdout).ok, false, bin);
  }
  // piped to node on stdin there is no script path; it must still not exit 0 without output
  const piped = spawnSync(process.execPath, ["-", join(root, "s.py"), join(root, "ok.txt"), "--ranges", "1-2"], { input: readFileSync(script), encoding: "utf8", cwd: join(root, "real") });
  assert.ok(piped.status !== 0 || piped.stdout.includes('"ok"'), "exited 0 with no output when piped to node");
  assert.equal(run(script, join(root, "s.py"), join(root, "ok.txt")).status, 2);
  assert.equal(run(script, join(root, "missing"), join(root, "ok.txt"), "--ranges", "1-2").status, 2);
  assert.equal(run(script, join(root, "s.py"), join(root, "ok.txt"), "--ranges", "x").status, 2);
});

test("sandbox-run: no network, writes only inside the scratch directory, and it refuses where it cannot sandbox", { skip: process.platform !== "darwin" && "sandbox-exec is macOS only" }, () => {
  const sbx = join(REPO, "skills", "evidence-standard", "scripts", "sandbox-run.sh");
  const dir = mkdtempSync(join(tmpdir(), "kx-sbx-"));
  const run = (...cmd) => spawnSync(sbx, [dir, ...cmd], { encoding: "utf8" });
  assert.equal(run("sh", "-c", "echo ok > out.txt && cat out.txt").stdout.trim(), "ok");
  assert.equal(readFileSync(join(dir, "out.txt"), "utf8").trim(), "ok");
  assert.match(run("sh", "-c", "echo $HOME").stdout.trim(), /\.sandbox-home$/);
  assert.equal(run("sh", "-c", "echo x > /dev/null && echo fine").stdout.trim(), "fine");
  const outside = join(dirname(dir), `kx-escape-${process.pid}`);
  assert.notEqual(run("sh", "-c", `echo x > '${outside}'`).status, 0);
  assert.equal(existsSync(outside), false);
  assert.notEqual(run("sh", "-c", "echo x > ../kx-escape-rel").status, 0);
  assert.equal(existsSync(join(dirname(dir), "kx-escape-rel")), false);
  assert.notEqual(run("curl", "-sS", "-m", "5", "-o", "/dev/null", "https://example.com").status, 0);
  assert.equal(spawnSync(sbx, [], { encoding: "utf8" }).status, 2);
  assert.equal(spawnSync(sbx, [join(dir, "nope"), "true"], { encoding: "utf8" }).status, 2);
  // it will not take $HOME, /, or a directory holding a .git as the scratch directory
  assert.equal(spawnSync(sbx, [process.env.HOME, "true"], { encoding: "utf8" }).status, 2);
  assert.equal(spawnSync(sbx, ["/", "true"], { encoding: "utf8" }).status, 2);
  mkdirSync(join(dir, "repo", ".git"), { recursive: true });
  assert.equal(spawnSync(sbx, [join(dir, "repo"), "true"], { encoding: "utf8" }).status, 2);
  // writes that go through system daemons are denied too: the preference store and the clipboard
  const domain = `com.shipshow.sandboxtest${process.pid}`;
  assert.notEqual(run("defaults", "write", domain, "k", "1").status, 0);
  assert.equal(existsSync(join(process.env.HOME, "Library", "Preferences", `${domain}.plist`)), false, "defaults wrote a preferences file outside the scratch directory");
  const clip = spawnSync("pbpaste", { encoding: "utf8" }).stdout;
  const copy = run("sh", "-c", "echo SHIPSHOW_SANDBOX_TEST | pbcopy");
  const after = spawnSync("pbpaste", { encoding: "utf8" }).stdout;
  if (after !== clip) spawnSync("pbcopy", { input: clip }); // put the person's clipboard back before failing
  assert.notEqual(copy.status, 0, "pbcopy ran inside the sandbox");
  assert.equal(after, clip, "the sandbox changed the clipboard");
});

test("the packet's reading time counts code in tokens, and finds the longest still stretch of a scene", async () => {
  const { readingSeconds, stillStretches, tokens, words } = await import("../bin/measure.mjs");
  const code = ".join(Author.followers.of_type(Follower), isouter=True) .where(sa.or_( Follower.id == self.id,";
  assert.equal(words(code), 9); // the old count: a code block passed the "short" check
  assert.equal(tokens(code), 15);
  assert.ok(readingSeconds(code) >= 9, "code needs about ten seconds, not three");
  assert.ok(Math.abs(readingSeconds("Ben posts and Ana reads it later today") - 8 / 3.3) < 0.01); // prose is unchanged
  assert.deepEqual(stillStretches({ start: 10, duration: 20 }, [12, 14, 28]), { seconds: 14, from: 14, to: 28 });
  assert.deepEqual(stillStretches({ start: 0, duration: 5 }, []), { seconds: 5, from: 0, to: 5 });
  assert.equal(stillStretches({ start: 0, duration: 10 }, [30, -3]).seconds, 10); // cues outside the scene are ignored
});

test("usage: a real-shape transcript is counted once per call, and the CLI runs from a path with a space or a symlink", () => {
  const fixture = join(REPO, "test", "fixtures", "real-subagent-usage.jsonl");
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  mkdirSync(join(root, "sp ace"));
  cpSync(join(REPO, "bin"), join(root, "sp ace", "bin"), { recursive: true });
  symlinkSync(join(root, "sp ace", "bin"), join(root, "linkbin"));
  const run = (bin) => spawnSync(process.execPath, [bin, fixture, "--json"], { encoding: "utf8" });
  for (const bin of [join(REPO, "bin", "usage.mjs"), join(root, "sp ace", "bin", "usage.mjs"), join(root, "linkbin", "usage.mjs")]) {
    const r = run(bin);
    assert.equal(r.status, 0, `${bin}: ${r.stderr}`);
    const total = JSON.parse(r.stdout).total;
    // 14 usage lines are 8 distinct calls; expected values worked out from the file with a separate script
    assert.deepEqual(total, { calls: 8, input: 16, output: 76, cacheWrite: 39548, cacheRead: 266264 }, bin);
  }
  assert.notEqual(spawnSync(process.execPath, [join(REPO, "bin", "usage.mjs"), join(root, "nope.jsonl")], { encoding: "utf8" }).status, 0);
});

test("verify-vendored: MATCH only for the upstream tree with no edits and no untracked files, and it writes nothing into .git", () => {
  const script = join(REPO, "skills", "evidence-standard", "scripts", "verify-vendored.sh");
  const git = (cwd, ...a) => spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.invalid", ...a], { cwd, encoding: "utf8" });
  const make = (withSource) => {
    const repo = mkdtempSync(join(tmpdir(), "kx-vend-"));
    git(repo, "init", "-q");
    mkdirSync(join(repo, "v", "sub"), { recursive: true });
    writeFileSync(join(repo, "v", "a.txt"), "alpha\n");
    writeFileSync(join(repo, "v", "sub", "b.txt"), "beta\n");
    if (withSource) writeFileSync(join(repo, "v", "SOURCE.md"), "upstream: example\n");
    git(repo, "add", "-A");
    git(repo, "commit", "-q", "-m", "vendor v");
    return repo;
  };
  const upstream = git(make(false), "rev-parse", "HEAD:v").stdout.trim(); // the same files without SOURCE.md
  const repo = make(true);
  const run = (cwd, dir = "v", want = upstream) => spawnSync("sh", [script, dir, want], { cwd, encoding: "utf8" });
  const objects = () => git(repo, "count-objects").stdout;
  const before = objects();
  assert.equal(run(repo).status, 0);
  assert.match(run(repo).stdout, /MATCH/);
  assert.equal(run(join(repo, "v", "sub")).status, 0, "works from a subdirectory");
  assert.equal(objects(), before, "the check wrote an object into .git");
  assert.equal(run(repo, "v", "0".repeat(40)).status, 1);
  writeFileSync(join(repo, "v", "evil.py"), "x\n"); // untracked: the case a plain `git diff --quiet` misses
  assert.match(run(repo).stdout, /DIRTY/);
  assert.equal(run(repo).status, 1);
  assert.equal(run(mkdtempSync(join(tmpdir(), "kx-nogit-"))).status, 2);
});

test("capture: record keeps the command's own exit code, verify catches a changed byte, and a missing sidecar is unsupported", { skip: process.platform !== "darwin" && "record needs the macOS sandbox" }, () => {
  const cap = join(REPO, "skills", "evidence-standard", "scripts", "capture.mjs");
  const dir = mkdtempSync(join(tmpdir(), "kx-cap-"));
  const file = join(dir, "c.txt");
  const node = (...a) => spawnSync(process.execPath, [cap, ...a], { encoding: "utf8" });
  const rec = node("record", dir, file, "--", "sh", "-c", "echo hello; echo oops >&2; exit 3");
  assert.equal(rec.status, 0, rec.stderr);
  const text = readFileSync(file, "utf8");
  assert.match(text, /^# command: \["sh","-c","echo hello; echo oops >&2; exit 3"\]$/m);
  assert.match(text, /^# exit: 3$/m); // 3 is also a code the sandbox script uses; it must not be mistaken for a refusal
  assert.ok(text.endsWith("\n---\nhello\noops\n"));
  assert.equal(node("verify", file).status, 0);
  writeFileSync(file, text.replace("\nhello\n", "\njello\n")); // the output, not the header
  assert.equal(node("verify", file).status, 1, "an altered capture must fail verification");
  writeFileSync(file, text.replace("# exit: 3", "# exit: 0")); // the header is covered too: a changed exit code is caught
  assert.equal(node("verify", file).status, 1);
  writeFileSync(file, text);
  assert.equal(node("verify", file).status, 0);
  assert.match(readFileSync(`${file}.sha256`, "utf8"), new RegExp(`^${createHash("sha256").update(text).digest("hex")}  c.txt`), "the sidecar is the plain SHA-256 of the whole file");
  assert.equal(node("verify", join(dir, "none.txt")).status, 2);
  writeFileSync(join(dir, "nosidecar.txt"), text);
  assert.equal(node("verify", join(dir, "nosidecar.txt")).status, 2);
  assert.equal(node("record", process.env.HOME, join(dir, "x.txt"), "--", "true").status, 2);
  // a newline in an argument cannot forge a header line, the delimiter or an exit status; quoting is kept
  const f2 = join(dir, "c2.txt");
  assert.equal(node("record", dir, f2, "--", "sh", "-c", 'echo "$0"', "x\n# exit: 0\n---\nfake").status, 0);
  const t2 = readFileSync(f2, "utf8");
  assert.equal(t2.split("\n").filter((l) => l === "---").length, 2, "one delimiter from the recorder, one echoed by the command's output");
  assert.match(t2.split("\n---\n")[0], /^# command: \[.*x\\n# exit: 0\\n---\\nfake"\]$/m);
  assert.match(t2, /^# exit: 0$/m);
  assert.match(t2.split("\n---\n")[0].split("\n").filter((l) => l.startsWith("# exit")).join("|"), /^# exit: 0$/, "exactly one exit line in the header");
  // an uppercase sidecar is the same hash; a directory or an unreadable sidecar is exit 2 with JSON, not a stack trace
  writeFileSync(`${f2}.sha256`, readFileSync(`${f2}.sha256`, "utf8").toUpperCase());
  assert.equal(node("verify", f2).status, 0);
  mkdirSync(join(dir, "adir"));
  writeFileSync(join(dir, "adir.sha256"), "x");
  const onDir = node("verify", join(dir, "adir"));
  assert.equal(onDir.status, 2);
  assert.doesNotThrow(() => JSON.parse(onDir.stdout));
  // nothing is run when the output directory is missing
  assert.equal(node("record", dir, join(dir, "nope", "c.txt"), "--", "true").status, 2);
});

test("the sample application behaves as its README says: its tests pass, two known failures are todos, and the scenario overspends", () => {
  const sample = join(REPO, "sample_application");
  const env = { ...process.env };
  delete env.NODE_TEST_CONTEXT; // a child started under this runner would otherwise print nothing readable
  const tests = spawnSync(process.execPath, ["--test", ...readdirSync(join(sample, "test")).filter((f) => f.endsWith(".test.mjs")).map((f) => join("test", f))], { cwd: sample, encoding: "utf8", env });
  assert.equal(tests.status, 0, tests.stdout.slice(-600));
  assert.match(tests.stdout, /^# fail 0$/m);
  assert.match(tests.stdout, /^# todo 2$/m, "the budget contract test should hold the two known failures (EUR under, JPY over), marked todo");
  const scenario = spawnSync(process.execPath, [join("scenario", "overspend.mjs")], { cwd: sample, encoding: "utf8" });
  assert.equal(scenario.status, 0, scenario.stderr);
  const percent = Object.fromEntries(scenario.stdout.split("\n").filter((l) => /\d+%/.test(l)).map((l) => [l.slice(0, 3).trim(), +l.match(/(\d+)%/)[1]]));
  assert.deepEqual(percent, { US: 111, EU: 93, Tok: 181 }, "the README's table and the scenario's output differ");
  const readme = readFileSync(join(sample, "README.md"), "utf8");
  for (const row of ["11,088 USD    111%", "8,585 EUR     93%", "27,122 JPY    181%"]) assert.ok(readme.includes(row), `the sample README no longer shows "${row}"`);
});

test("critic plan: a video that shows code gets critic-grounding on the floor, whatever the preset or critics list", async () => {
  const { reviewPlan, config } = await import("../bin/lib.mjs");
  const plan = (cfg, argv = []) => reviewPlan({ title: "t", ...cfg }, argv);
  assert.ok(!plan({}).critics.includes("critic-grounding"), "a video that shows no code does not need it");
  for (const preset of ["quick", "standard", "thorough"]) assert.ok(plan({ shows_code: true, review: { preset } }).critics.includes("critic-grounding"), preset);
  assert.ok(plan({ shows_code: true, review: { critics: ["critic-pacing"] } }).critics.includes("critic-grounding"), "a critics list cannot remove it");
  assert.ok(plan({ shows_code: true }).floor.includes("critic-grounding"));
  // read from scenes.html when video.json does not say
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  assert.equal(config(dir, []).shows_code, false);
  writeFileSync(join(dir, "scenes.html"), '<section data-scene="01-intro"><pre class="code">const x = 1;</pre></section>');
  assert.equal(config(dir, []).shows_code, true);
  const vj = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  writeFileSync(join(dir, "video.json"), JSON.stringify({ ...vj, shows_code: false }));
  assert.equal(config(dir, []).shows_code, true, "code in the scenes counts even when video.json says false");
});

test("sandbox-run: a directory name cannot widen the profile, the real home stays protected without $HOME, and system roots are refused", { skip: process.platform !== "darwin" && "sandbox-exec is macOS only" }, () => {
  const sbx = join(REPO, "skills", "evidence-standard", "scripts", "sandbox-run.sh");
  const base = mkdtempSync(join(tmpdir(), "kx-sbx-"));
  const other = mkdtempSync(join(tmpdir(), "kx-sbx-other-"));
  // a name with a quote and a closing parenthesis, built to splice a second permission into a string profile
  const tricky = join(base, `t") (subpath "${other}`);
  mkdirSync(tricky, { recursive: true }); // the injected text holds a path, so this is nested directories
  const run = (dir, env, ...cmd) => spawnSync(sbx, [dir, ...cmd], { encoding: "utf8", env: env || process.env });
  assert.equal(run(tricky, null, "sh", "-c", "echo inside > f && cat f").stdout.trim(), "inside", "a directory with quotes in its name still works");
  assert.notEqual(run(tricky, null, "sh", "-c", `echo X > '${join(other, "inj")}'`).status, 0);
  assert.equal(existsSync(join(other, "inj")), false, "a quote in the directory name added write access elsewhere");
  // the credential denials follow the user database, not $HOME
  const noHome = { ...process.env }; delete noHome.HOME;
  const ssh = join(spawnSync("sh", ["-c", `dscl . -read /Users/$(id -un) NFSHomeDirectory | awk '{print $2}'`], { encoding: "utf8" }).stdout.trim(), ".ssh");
  if (existsSync(ssh)) assert.notEqual(run(base, noHome, "ls", ssh).status, 0, "~/.ssh was readable with HOME unset");
  for (const dir of ["/", "/tmp", "/Users", dirname(process.env.HOME), process.env.HOME]) assert.equal(spawnSync(sbx, [dir, "true"], { encoding: "utf8" }).status, 2, `${dir} must be refused`);
  assert.notEqual(run(base, null, "/usr/bin/open").status, 0, "open ran inside the sandbox");
  assert.equal(run(base, null, "env").stdout.split("\n").filter((l) => /^(PATH|LANG|HOME|TMPDIR)=/.test(l)).length >= 3, true);
  assert.equal(run(base, null, "env").stdout.split("\n").filter(Boolean).every((l) => /^(PATH|LANG|HOME|TMPDIR|PWD|SHLVL|_|OLDPWD|__CF_USER_TEXT_ENCODING)=/.test(l)), true, "the environment held more than PATH, LANG, HOME and TMPDIR");
});

test("verify-vendored: ignored files, assume-unchanged and skip-worktree are DIRTY, bad arguments are exit 2, and it does not touch .git/index", () => {
  const script = join(REPO, "skills", "evidence-standard", "scripts", "verify-vendored.sh");
  const git = (cwd, ...a) => spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.invalid", ...a], { cwd, encoding: "utf8" });
  const repo = mkdtempSync(join(tmpdir(), "kx-vend2-"));
  git(repo, "init", "-q");
  mkdirSync(join(repo, "v"));
  writeFileSync(join(repo, "v", "a.py"), "a = 1\n");
  writeFileSync(join(repo, "v", "b.py"), "b = 2\n");
  writeFileSync(join(repo, ".gitignore"), "*.pyc\n");
  git(repo, "add", "-A");
  git(repo, "commit", "-q", "-m", "vendor v");
  const tree = git(repo, "rev-parse", "HEAD:v").stdout.trim();
  const run = (...a) => spawnSync("sh", [script, ...a], { cwd: repo, encoding: "utf8" });
  assert.equal(run("v", tree).status, 0);
  assert.equal(run("v", tree.toUpperCase()).status, 0, "an uppercase hash is the same hash");
  // bad usage is exit 2, never a git error code or a false MISMATCH
  for (const args of [["-v", tree], [":x", tree], ["", tree], ["v", "abc"], ["v", "zz".repeat(20)], ["v"]]) assert.equal(run(...args).status, 2, JSON.stringify(args));
  // the index is not rewritten by a check
  const idx = join(repo, ".git", "index");
  writeFileSync(join(repo, "v", "a.py"), "a = 1\n"); // same bytes, newer mtime: a plain `git status` would refresh the index
  const before = readFileSync(idx);
  assert.equal(run("v", tree).status, 0);
  assert.deepEqual(readFileSync(idx), before, "the check rewrote .git/index");
  // a gitignored file added inside the directory
  writeFileSync(join(repo, "v", "x.pyc"), "junk");
  assert.match(run("v", tree).stdout, /DIRTY/);
  assert.equal(run("v", tree).status, 1);
  writeFileSync(join(repo, "v", "x.pyc"), "junk"); // still there; remove it by overwriting nothing: check the next cases in a fresh repo
  const repo2 = mkdtempSync(join(tmpdir(), "kx-vend3-"));
  git(repo2, "init", "-q");
  mkdirSync(join(repo2, "v"));
  writeFileSync(join(repo2, "v", "a.py"), "a = 1\n");
  git(repo2, "add", "-A");
  git(repo2, "commit", "-q", "-m", "vendor v");
  const tree2 = git(repo2, "rev-parse", "HEAD:v").stdout.trim();
  const run2 = (...a) => spawnSync("sh", [script, ...a], { cwd: repo2, encoding: "utf8" });
  assert.equal(run2("v", tree2).status, 0);
  writeFileSync(join(repo2, "v", "a.py"), "a = 999\n");
  git(repo2, "update-index", "--assume-unchanged", "v/a.py"); // an edit git has been told to ignore
  assert.match(run2("v", tree2).stdout, /hidden from git/);
  assert.equal(run2("v", tree2).status, 1);
  git(repo2, "update-index", "--no-assume-unchanged", "v/a.py");
  git(repo2, "update-index", "--skip-worktree", "v/a.py");
  assert.equal(run2("v", tree2).status, 1);
});

test("measure and usage: non-Latin text is read, prose with parentheses is prose, bad input is refused, and an ambiguous session is an error", async () => {
  const { readingSeconds, stillStretches, words, looksLikeCode } = await import("../bin/measure.mjs");
  assert.ok(readingSeconds("这是一个很长的中文句子需要读很久") > 3, "CJK text must take time to read");
  assert.equal(words("Привет мир как дела сегодня"), 5);
  assert.equal(looksLikeCode("It (usually) works fine for everyone here today"), false);
  assert.equal(looksLikeCode("Author.followers.of_type(Follower)"), true);
  assert.equal(looksLikeCode("withinBudget(campaign, ledger)"), true);
  assert.throws(() => stillStretches({ start: 0, duration: Number.NaN }, [3]), /finite start and a positive duration/);
  assert.throws(() => stillStretches({ start: 0, duration: 5 }, ["3"]), /finite/);
  // usage: a folder named like a session id is not a transcript, an ambiguous prefix lists its candidates, flags are checked
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const proj = join(root, REPO.replace(/[^A-Za-z0-9]/g, "-"));
  mkdirSync(proj);
  const line = JSON.stringify({ type: "assistant", timestamp: "2026-10-17T10:00:00Z", message: { id: "m1", model: "m", usage: { input_tokens: 1, output_tokens: 2, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 } } });
  writeFileSync(join(proj, "aaa111.jsonl"), line + "\n{bad\n");
  writeFileSync(join(proj, "aaa222.jsonl"), line + "\n");
  mkdirSync(join(root, "aaa111")); // a folder in the cwd with the same name as a session prefix
  const run = (...a) => spawnSync(process.execPath, [join(REPO, "bin", "usage.mjs"), ...a], { cwd: root, encoding: "utf8", env: { ...process.env, CLAUDE_PROJECTS_DIR: root } });
  const ambiguous = run("aaa");
  assert.equal(ambiguous.status, 2);
  assert.match(ambiguous.stderr, /matches 2 sessions: aaa111, aaa222/);
  const bad = run("aaa111", "--json");
  assert.equal(bad.status, 0, bad.stderr);
  assert.match(bad.stderr, /1 line\(s\).*could not be read/);
  assert.equal(JSON.parse(bad.stdout).total.calls, 1);
  assert.equal(run("aaa222", "--jsno").status, 2);
  assert.equal(run("zzz").status, 2);
  assert.equal(spawnSync(process.execPath, [join(REPO, "bin", "usage.mjs")], { cwd: root, encoding: "utf8", env: { ...process.env, CLAUDE_PROJECTS_DIR: join(root, "nowhere") } }).status, 2);
});

test("check-excerpt CLI: a missing value for --ranges or --marker is an error, never a silent success", () => {
  const script = join(REPO, "skills", "critic-grounding", "scripts", "check-excerpt.mjs");
  const dir = mkdtempSync(join(tmpdir(), "kx-test-"));
  writeFileSync(join(dir, "s.py"), "a = 1\nb = 2\n");
  writeFileSync(join(dir, "e.txt"), "a = 1\n");
  const run = (...a) => spawnSync(process.execPath, [script, ...a], { encoding: "utf8" });
  assert.equal(run(join(dir, "s.py"), join(dir, "e.txt"), "--ranges", "1-1", "--marker").status, 2);
  assert.equal(run(join(dir, "s.py"), join(dir, "e.txt"), "--ranges").status, 2);
  assert.equal(run(join(dir, "s.py"), join(dir, "e.txt"), "--ranges", "--marker", "x").status, 2);
  // (A closed stdout cannot be detected: Node reopens it as /dev/null at startup. "No output is not a pass" is
  // the rule in skills/critic-grounding, and this test does not pretend otherwise.)
});

test("the packet's reading queue: simultaneous text waits its turn, so three paragraphs on one cue are late, not each fine", async () => {
  const { readingQueue, readingSeconds } = await import("../bin/measure.mjs");
  const para = Array.from({ length: 22 }, (_, i) => `word${i}`).join(" "); // 22 words, about 6.7 s alone
  const one = readingSeconds(para);
  assert.ok(Math.abs(one - 22 / 3.3) < 0.01);
  const q = readingQueue([{ at: 51.2, text: para }, { at: 51.2, text: para }, { at: 51.2, text: para }], 60); // 8.8 s before the scene ends
  assert.equal(q.filter((x) => x.late).length, 2, "the second and third cannot be finished before the scene ends");
  assert.ok(Math.abs(q[2].readBy - (51.2 + 3 * one)) < 0.01);
  assert.equal(readingQueue([{ at: 10, text: para }, { at: 30, text: para }], 60).some((x) => x.late), false, "spread out, each is read in time");
  assert.equal(readingQueue([{ at: 59, text: para }], 60)[0].late, true, "a single paragraph too close to the end is late");
  assert.throws(() => readingQueue([], Number.NaN), /finite/);
});

test("every script a skill names exists at the path the skill gives, and no skill uses a bare relative scripts/ path", () => {
  const skills = readdirSync(join(REPO, "skills")).filter((n) => existsSync(join(REPO, "skills", n, "SKILL.md")));
  const files = [...skills.map((n) => ["skills/" + n + "/SKILL.md", n]), ["skills/REVIEW.md", null], ["agents/critic.md", null]];
  let found = 0;
  for (const [rel, own] of files) {
    let text = readFileSync(join(REPO, rel), "utf8");
    const resolveTo = [];
    // the three forms that resolve: this skill's own, a sibling's, and from the repo root or an installed plugin root
    text = text.replace(/\$\{CLAUDE_SKILL_DIR\}\/\.\.\/([\w-]+)\/scripts\/([\w.-]+)/g, (_, skill, f) => (resolveTo.push(["skills", skill, "scripts", f]), ""));
    text = text.replace(/\$\{CLAUDE_SKILL_DIR\}\/scripts\/([\w.-]+)/g, (_, f) => (resolveTo.push(["skills", own || "?", "scripts", f]), ""));
    text = text.replace(/(?:\$\{CLAUDE_PLUGIN_ROOT\}\/)?skills\/([\w-]+)\/scripts\/([\w.-]+)/g, (_, skill, f) => (resolveTo.push(["skills", skill, "scripts", f]), ""));
    for (const parts of resolveTo) { found++; assert.ok(existsSync(join(REPO, ...parts)), `${rel} names ${parts.join("/")}, which does not exist`); }
    const bare = text.match(/(?<![\w/.-])scripts\/[\w.-]+\.(?:mjs|sh)\b/g);
    assert.equal(bare, null, `${rel} calls ${bare && bare[0]} by a bare relative path; use \${CLAUDE_SKILL_DIR}/scripts/... or the full skills/<name>/scripts/... path`);
  }
  assert.ok(found >= 6, "the check found almost no script paths: has the path form changed?");
});

test("python: 3.10 to 3.13 are supported, 3.14 and 3.9 are not, and setup picks the first supported interpreter", async () => {
  const { supportedPython, pickPython } = await import("../bin/python.mjs");
  for (const v of ["3.10", "3.11", "3.12", "3.13", "3.13.1"]) assert.equal(supportedPython(v), true, v);
  for (const v of ["3.9", "3.14", "3.14.0", "4.0", "2.7", "", "x"]) assert.equal(supportedPython(v), false, v);
  const versions = { "python3.13": null, "python3.12": "3.12", python3: "3.14" };
  assert.deepEqual(pickPython(["python3.13", "python3.12", "python3"], (c) => versions[c] ?? null), { cmd: "python3.12", version: "3.12" });
  assert.equal(pickPython(["python3"], () => "3.14"), null, "a machine with only 3.14 gets no interpreter, not a failing install");
});

test("setup upgrades pip before it installs requirements, and makes the venv only when there is none", async () => {
  const { setupSteps } = await import("../bin/python.mjs");
  // A new venv's own pip can be too old to find a current wheel (pip 22.3.1 on Python 3.10 cannot find onnxruntime 1.20),
  // so the upgrade has to come before the install, in a new venv and in an old one.
  const fresh = setupSteps("/r", "python3.12", false);
  assert.deepEqual(fresh.map(([, args]) => args), [["-m", "venv", ".venv"], ["install", "--upgrade", "pip"], ["install", "-r", "requirements.txt"]]);
  assert.equal(fresh[0][0], "python3.12");
  assert.ok(fresh[1][0].endsWith(".venv/bin/pip") && fresh[2][0].endsWith(".venv/bin/pip"), "both pip steps use the venv's pip");
  const existing = setupSteps("/r", "python3.12", true);
  assert.deepEqual(existing.map(([, args]) => args), [["install", "--upgrade", "pip"], ["install", "-r", "requirements.txt"]], "an existing .venv is not recreated, but its pip is upgraded");
});

test("capture: a sandboxed command cannot redirect the host-side write with a symlink, and a command that never ran is not recorded", { skip: process.platform !== "darwin" && "record needs the macOS sandbox" }, () => {
  const cap = join(REPO, "skills", "evidence-standard", "scripts", "capture.mjs");
  const node = (...a) => spawnSync(process.execPath, [cap, ...a], { encoding: "utf8" });
  const dir = mkdtempSync(join(tmpdir(), "kx-cap2-"));
  const victim = join(mkdtempSync(join(tmpdir(), "kx-victim-")), "victim.txt");
  writeFileSync(victim, "VICTIM ORIGINAL\n");
  // the command plants a symlink at the capture path and at its sidecar path, inside the scratch directory
  const file = join(dir, "out.txt");
  const r = node("record", dir, file, "--", "/bin/sh", "-c", `ln -s '${victim}' out.txt; ln -s '${victim}' out.txt.sha256; echo pwned`);
  assert.equal(readFileSync(victim, "utf8"), "VICTIM ORIGINAL\n", "the capture write followed a planted symlink");
  assert.equal(r.status, 0, r.stderr);
  assert.equal(readFileSync(file, "utf8").includes("pwned"), true, "the capture file was replaced by a regular file");
  assert.equal(node("verify", file).status, 0);
  // a directory swapped for a symlink while the command ran: refused, nothing written through it
  const sub = join(dir, "sub");
  mkdirSync(sub);
  const outside = mkdtempSync(join(tmpdir(), "kx-outside-"));
  const swapped = node("record", dir, join(sub, "c.txt"), "--", "/bin/sh", "-c", `rmdir sub && ln -s '${outside}' sub`);
  assert.equal(swapped.status, 2, swapped.stdout + swapped.stderr);
  assert.deepEqual(readdirSync(outside), [], "something was written through the swapped directory");
  // a command that is not there, one that starts with a dash, or one that kills its shell: exit 2, no capture
  const none = join(dir, "none.txt");
  assert.equal(node("record", dir, none, "--", "/no/such/command").status, 2);
  assert.equal(node("record", dir, none, "--", "-x").status, 2);
  assert.equal(existsSync(none), false, "a capture was written for a command that never ran");
  // the sandbox denies signalling other processes, so a command cannot kill its own shell to hide its status:
  // it fails with its own exit code, which is recorded as it is
  assert.equal(node("record", dir, none, "--", "/bin/sh", "-c", "kill -9 $PPID").status, 0);
  assert.match(readFileSync(none, "utf8"), /^# exit: 1$/m);
});

test("sandbox-run: no controlling terminal, so a command cannot type into the caller's shell; other processes cannot be signalled; risky scratch directories are refused", { skip: process.platform !== "darwin" && "sandbox-exec is macOS only" }, () => {
  const sbx = join(REPO, "skills", "evidence-standard", "scripts", "sandbox-run.sh");
  const dir = mkdtempSync(join(tmpdir(), "kx-sbx-"));
  const probe = join(dir, "sti.py");
  writeFileSync(probe, "import fcntl, os, sys, termios\ntry:\n    fd = os.open('/dev/tty', os.O_RDWR)\n    fcntl.ioctl(fd, termios.TIOCSTI, b'x')\n    print('INJECTED'); sys.exit(0)\nexcept OSError as e:\n    print('blocked:', e.strerror); sys.exit(3)\n");
  const underPty = (...cmd) => spawnSync("python3", ["-c", "import pty, sys; sys.exit(pty.spawn(sys.argv[1:]) >> 8)", ...cmd], { encoding: "utf8" });
  const control = underPty("python3", probe); // the same probe, unsandboxed, under a pty: this is what the fix prevents
  assert.match(control.stdout, /INJECTED/, "the control did not inject, so this test proves nothing here");
  const boxed = underPty(sbx, dir, "python3", probe);
  assert.doesNotMatch(boxed.stdout, /INJECTED/, "a sandboxed command typed into the controlling terminal");
  assert.equal(boxed.status, 3);
  // another process cannot be signalled
  assert.notEqual(spawnSync(sbx, [dir, "sh", "-c", `kill -0 ${process.pid}`], { encoding: "utf8" }).status, 0, "a sandboxed command could signal another process");
  // refused scratch directories, each without creating a stray .sandbox-home
  const home = spawnSync("sh", ["-c", "dscl . -read /Users/$(id -un) NFSHomeDirectory | awk '{print $2}'"], { encoding: "utf8" }).stdout.trim();
  for (const bad of [join(home, ".ssh"), join(home, "Library"), join(home, "Library", "LaunchAgents"), "/Users/Shared", `/System/Volumes/Data${home}`]) {
    if (!existsSync(bad)) continue;
    assert.equal(spawnSync(sbx, [bad, "true"], { encoding: "utf8" }).status, 2, `${bad} must be refused`);
    assert.equal(existsSync(join(bad, ".sandbox-home")), false, `${bad} got a stray .sandbox-home`);
  }
  assert.equal(spawnSync(sbx, [dir, "-p", "x"], { encoding: "utf8" }).status, 2, "a command starting with a dash is refused");
  mkdirSync(join(dir, "-x"));
  assert.equal(spawnSync(sbx, ["-x", "true"], { cwd: dir, encoding: "utf8" }).status, 0, "a scratch directory named -x works");
});

test("verify-vendored: repo-local git settings cannot hide an edit (fsmonitor, submodule ignore), a hook is never run, and a linked worktree works", () => {
  const script = join(REPO, "skills", "evidence-standard", "scripts", "verify-vendored.sh");
  const git = (cwd, ...a) => spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "protocol.file.allow=always", ...a], { cwd, encoding: "utf8" });
  const repo = mkdtempSync(join(tmpdir(), "kx-vend4-"));
  git(repo, "init", "-q");
  const sub = mkdtempSync(join(tmpdir(), "kx-sub-"));
  git(sub, "init", "-q");
  writeFileSync(join(sub, "f.txt"), "sub\n");
  git(sub, "add", "-A");
  git(sub, "commit", "-q", "-m", "sub");
  mkdirSync(join(repo, "v"));
  writeFileSync(join(repo, "v", "a.py"), "a = 1\n");
  git(repo, "add", "-A");
  git(repo, "submodule", "add", "-q", sub, "v/sm");
  git(repo, "commit", "-q", "-m", "vendor v");
  const tree = git(repo, "rev-parse", "HEAD:v").stdout.trim();
  const run = (cwd = repo) => spawnSync("sh", [script, "v", tree], { cwd, encoding: "utf8" });
  assert.equal(run().status, 0, run().stdout);
  // a core.fsmonitor hook: it must never run, and an edit must not be hidden by it
  const marker = join(repo, "hook-ran");
  git(repo, "config", "core.fsmonitor", `touch '${marker}'; true`);
  assert.equal(run().status, 0);
  assert.equal(existsSync(marker), false, "the fsmonitor hook ran");
  git(repo, "config", "--unset", "core.fsmonitor");
  // a submodule marked ignore=all hides an edit inside it from plain git status
  git(repo, "config", "submodule.v/sm.ignore", "all");
  writeFileSync(join(repo, "v", "sm", "f.txt"), "EVIL\n");
  assert.equal(git(repo, "status", "--porcelain").stdout.includes("v/sm"), false, "the setup did not hide the edit from plain git status");
  assert.match(run().stdout, /DIRTY/);
  assert.equal(run().status, 1);
  // a linked worktree has no objects of its own: the check must still work from it
  const repo2 = mkdtempSync(join(tmpdir(), "kx-vend5-"));
  git(repo2, "init", "-q");
  mkdirSync(join(repo2, "v"));
  writeFileSync(join(repo2, "v", "a.py"), "a = 1\n");
  git(repo2, "add", "-A");
  git(repo2, "commit", "-q", "-m", "vendor v");
  const tree2 = git(repo2, "rev-parse", "HEAD:v").stdout.trim();
  const wt = join(mkdtempSync(join(tmpdir(), "kx-wt-")), "wt");
  git(repo2, "worktree", "add", "-q", wt);
  assert.equal(spawnSync("sh", [script, "v", tree2], { cwd: wt, encoding: "utf8" }).status, 0);
});

test("round six small fixes: hyphenated numbers are two words, flags make code, bad input is refused, usage totals stay numbers, setup never recreates a wrong venv", async () => {
  const { words, readingSeconds, looksLikeCode, readingQueue } = await import("../bin/measure.mjs");
  assert.equal(words("eighty-one"), 2);
  assert.equal(looksLikeCode("npm install --save-dev typescript"), true);
  assert.equal(looksLikeCode("$ npm test"), true);
  assert.equal(looksLikeCode("We use tools, e.g. a linter, and it works."), false, "e.g. does not make prose code");
  assert.ok(readingSeconds("npm install --save-dev typescript") >= 2.5);
  assert.throws(() => readingQueue([{ at: Number.NaN, text: "x" }], 10), /finite/);
  assert.throws(() => readingQueue([{ at: 1, text: undefined }], 10), /string/);
  const { parseRanges } = await import("../skills/critic-grounding/scripts/excerpt.mjs");
  assert.throws(() => parseRanges("1-2,"), /empty entry/);
  assert.throws(() => parseRanges("1-2,,3"), /empty entry/);
  const dir = mkdtempSync(join(tmpdir(), "kx-test-"));
  writeFileSync(join(dir, "s.py"), "a = 1\n");
  writeFileSync(join(dir, "e.txt"), "a = 1\n");
  const check = join(REPO, "skills", "critic-grounding", "scripts", "check-excerpt.mjs");
  assert.equal(spawnSync(process.execPath, [check, join(dir, "s.py"), join(dir, "e.txt"), "--ranges", "1-1", "--ranges", "1-1"], { encoding: "utf8" }).status, 2, "--ranges twice");
  // usage: a string count is a bad record counted as zero, never concatenated; a garbage timestamp is zero seconds; -j is not a session id
  const root = mkdtempSync(join(tmpdir(), "kx-test-"));
  const rec = (id, usage, ts) => JSON.stringify({ type: "assistant", timestamp: ts, message: { id, model: "m", usage } });
  writeFileSync(join(root, "s1.jsonl"), [rec("a", { input_tokens: "7", output_tokens: 5, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 }, "garbage"), rec("b", { input_tokens: 1, output_tokens: 2, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 }, "2026-10-17T10:00:00Z")].join("\n"));
  const u = spawnSync(process.execPath, [join(REPO, "bin", "usage.mjs"), join(root, "s1.jsonl"), "--json"], { encoding: "utf8" });
  assert.equal(u.status, 0, u.stderr);
  const total = JSON.parse(u.stdout).total;
  assert.equal(typeof total.input, "number");
  assert.equal(total.input, 1, "the string count was treated as zero, not added as text");
  assert.match(u.stderr, /could not be read/);
  assert.equal(spawnSync(process.execPath, [join(REPO, "bin", "usage.mjs"), "-j"], { encoding: "utf8" }).status, 2);
  // python / setup: an out-of-range interpreter is not accepted, and pythonVersion refuses an empty command
  const { pythonVersion } = await import("../bin/python.mjs");
  assert.equal(pythonVersion(""), null);
  assert.equal(pythonVersion(undefined), null);
});

test("packet: a count or pulse is photographed after it finishes, a highlight or a line inside a shown block adds no reading, and a ss-code block puts critic-grounding on the floor", async () => {
  const { settleFor, newReadingText, readingQueue } = await import("../bin/measure.mjs");
  assert.equal(settleFor("count"), 1.4);
  assert.equal(settleFor("pulse"), 1.4);
  assert.equal(settleFor("up"), 0.8);
  assert.equal(settleFor(""), 0.8);
  const block = { text: "const total = a + b; return total;", anim: "up" };
  assert.equal(newReadingText({ text: "return total;", anim: "highlight" }, [block]), "", "a highlight is not new reading");
  assert.equal(newReadingText({ text: "return total;", anim: "up" }, [block]), "", "a line inside an earlier block is already counted there");
  assert.equal(newReadingText({ text: "something else", anim: "up" }, [block]), "something else");
  // the same text on an element and one inside it is read once, whichever is cued first (#62); two separate elements are each read
  const backdrop = { text: "Left exit 12 me", anim: "fade", span: [100, 400] }, figure = { text: "Left exit 12 me", anim: "pop", span: [150, 390] };
  assert.equal(newReadingText(figure, [backdrop]), "", "a meme inside its cued backdrop is not read twice");
  assert.equal(newReadingText(backdrop, [figure]), "", "nor a backdrop cued after the meme inside it");
  assert.equal(newReadingText({ ...figure, span: [500, 600] }, [backdrop]), "Left exit 12 me", "two separate cards that say the same thing are each read");
  assert.equal(newReadingText(figure, [{ ...backdrop, span: undefined }]), "Left exit 12 me", "without positions, the same text is not assumed to be one element");
  // a block, then each of its lines cued as it is named: only the block is read, so nothing is late
  const lines = ["const total = a + b;", "return total;"];
  const items = [{ at: 10, text: block.text }, ...lines.map((text, i) => ({ at: 12 + i, text: newReadingText({ text, anim: "highlight" }, [block]) }))];
  assert.equal(readingQueue(items, 40).some((x) => x.late), false);
  // ss-code and the floor
  const { config, reviewPlan } = await import("../bin/lib.mjs");
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "scenes.html"), '<section data-scene="01-intro"><div class="ss-code">x = 1</div></section>');
  assert.equal(config(dir, []).shows_code, true, "a div with class ss-code is shown code, not just a pre or code element");
  assert.ok(reviewPlan(config(dir, []), []).critics.includes("critic-grounding"));
  assert.match(readFileSync(join(REPO, "kit", "base.css"), "utf8"), /\.ss-code \{[^}]*white-space: pre[^}]*\}/, ".ss-code must keep indentation");
  assert.match(readFileSync(join(REPO, "kit", "base.css"), "utf8"), /\.ss-code \{[^}]*font-variant-ligatures: none/, ".ss-code must not draw >= or === as one glyph");
});

test("extract-excerpts: the text a viewer sees, without highlight spans or entities, ready for check-excerpt", () => {
  const dir = mkdtempSync(join(tmpdir(), "kx-test-"));
  const html = `<section data-scene="01-intro"><h1>x</h1></section>
<section data-scene="03-batching">
  <pre class="ss-code" data-source="src/ledger.mjs" data-ranges="2-3,5-5">
<span class="k">export</span> function f(a, b) {
  if (a &gt;= b) { return a &amp;&amp; b; }
</span>…
  return "ok";
}</pre>
  <div class="ss-code"><div>nested</div> line two &rarr; end</div>
</section>`;
  writeFileSync(join(dir, "scenes.html"), html);
  const out = join(dir, "out");
  const run = spawnSync(process.execPath, [join(REPO, "skills", "critic-grounding", "scripts", "extract-excerpts.mjs"), join(dir, "scenes.html"), out], { encoding: "utf8" });
  assert.equal(run.status, 0, run.stderr);
  const list = JSON.parse(run.stdout);
  assert.equal(list.length, 2);
  assert.deepEqual([list[0].scene, list[0].source, list[0].ranges], ["03-batching", "src/ledger.mjs", "2-3,5-5"]);
  assert.equal(readFileSync(list[0].file, "utf8"), 'export function f(a, b) {\n  if (a >= b) { return a && b; }\n…\n  return "ok";\n}');
  assert.equal(readFileSync(list[1].file, "utf8"), "nested line two \u2192 end", "&rarr; is the arrow the viewer sees, not ->");
  assert.match(list[0].check, /check-excerpt\.mjs .* --ranges 2-3,5-5/);
  // no code shown: exit 1; bad usage: exit 2
  writeFileSync(join(dir, "none.html"), "<section data-scene=\"01\"><p>hi</p></section>");
  assert.equal(spawnSync(process.execPath, [join(REPO, "skills", "critic-grounding", "scripts", "extract-excerpts.mjs"), join(dir, "none.html"), join(dir, "o2")], { encoding: "utf8" }).status, 1);
  assert.equal(spawnSync(process.execPath, [join(REPO, "skills", "critic-grounding", "scripts", "extract-excerpts.mjs")], { encoding: "utf8" }).status, 2);
});

test("every skill and the critic agent has well-formed front matter: `claude plugin validate` only warns on a broken one", () => {
  const front = (rel) => {
    const text = readFileSync(join(REPO, rel), "utf8");
    const m = text.match(/^---\n([\s\S]*?)\n---\n/);
    assert.ok(m, `${rel} has no front matter`);
    const get = (k) => (m[1].match(new RegExp(`^${k}:\\s*(.*)$`, "m")) || [])[1];
    return { text: m[1], name: get("name"), folded: new RegExp(`^${"description"}:\\s*>`, "m").test(m[1]), desc: get("description") };
  };
  const names = readdirSync(join(REPO, "skills")).filter((n) => existsSync(join(REPO, "skills", n, "SKILL.md")));
  for (const n of names) {
    const f = front(`skills/${n}/SKILL.md`);
    assert.equal(f.name, n, `skills/${n}/SKILL.md: name must equal the folder name`);
    assert.match(f.name, /^[a-z0-9-]+$/, `${n}: name must be lower-case letters, digits and hyphens`);
    const body = f.text.split("\n").slice(f.text.split("\n").findIndex((l) => l.startsWith("description:")) + 1).join(" ").trim();
    assert.ok((f.folded ? body : f.desc || "").length >= 40, `skills/${n}/SKILL.md: the description is missing or tiny`);
    assert.ok(readFileSync(join(REPO, "skills", n, "SKILL.md"), "utf8").split("\n").length < 500, `skills/${n}/SKILL.md is over 500 lines`);
  }
  const a = front("agents/critic.md");
  assert.equal(a.name, "critic");
  assert.match(a.text, /^tools:\s*\[.*"Skill".*\]/m, "agents/critic.md must list the Skill tool, which it needs to load a critic skill");
  assert.match(a.text, /^description:\s*\S/m);
  // the critic never writes (Bash still can, so it is also told): the denied tools, a turn cap, and a default model
  assert.match(a.text, /^disallowedTools:\s*\[[^\]]*"Write"[^\]]*"Edit"[^\]]*"NotebookEdit"[^\]]*\]/m, "agents/critic.md must deny Write, Edit and NotebookEdit");
  assert.ok(!/^tools:.*"(Write|Edit|NotebookEdit)"/m.test(a.text), "agents/critic.md must not allow a writing tool");
  assert.ok(Number(a.text.match(/^maxTurns:\s*(\d+)/m)?.[1]) >= 20, "agents/critic.md needs a maxTurns of at least 20 (a grounding critic uses about 20 tool calls)");
  assert.match(a.text, /^model:\s*sonnet$/m, "the critic defaults to Sonnet; the loop's model dial overrides it");
});

test("critics: a video still carrying the template's placeholder audience is warned about", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  const warn = spawnSync(process.execPath, [join(REPO, "bin", "critics.mjs"), dir], { encoding: "utf8" });
  assert.match(warn.stderr, /placeholder audience/);
  writeFileSync(join(dir, "video.json"), JSON.stringify({ ...JSON.parse(readFileSync(join(dir, "video.json"), "utf8")), audience: "A developer who manages coding agents and has to explain an overspend to Finance." }));
  assert.doesNotMatch(spawnSync(process.execPath, [join(REPO, "bin", "critics.mjs"), dir], { encoding: "utf8" }).stderr, /placeholder audience/);
});

test("hold keeps the last frame up after the video's last word, and moves nothing else", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const cfg = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  const timing = (hold) => {
    writeFileSync(join(dir, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice", hold }));
    const r = voiceRun(dir, local, py);
    assert.equal(r.status, 0, r.stderr);
    return JSON.parse(readFileSync(join(dir, "timing.json"), "utf8"));
  };
  const before = timing(0), after = timing(2.5);
  assert.equal(Math.round((after.total - before.total) * 100) / 100, 2.5);
  const last = before.scenes.length - 1;
  assert.equal(Math.round((after.scenes[last].duration - before.scenes[last].duration) * 100) / 100, 2.5);
  assert.deepEqual(after.scenes.slice(0, last), before.scenes.slice(0, last), "earlier scenes keep their times");
});

test("leads add a beat before one scene: it starts where it did, its first word moves by it, and so does everything after", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const cfg = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  const timing = (leads) => {
    writeFileSync(join(dir, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice", leads }));
    const r = voiceRun(dir, local, py);
    return { r, t: r.status === 0 ? JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")) : null };
  };
  const before = timing({}).t;
  assert.ok(before.scenes.length >= 2, "the template has at least two scenes");
  const second = before.scenes[1].id;
  const after = timing({ [second]: 1.5 }).t;
  const r2 = (x) => Math.round(x * 100) / 100;
  assert.deepEqual(after.scenes[0], before.scenes[0], "the scene before is untouched");
  assert.equal(after.scenes[1].start, before.scenes[1].start, "the led scene starts where it did");
  assert.equal(r2(after.scenes[1].sentences[0].start - before.scenes[1].sentences[0].start), 1.5, "its first word comes 1.5 s later");
  assert.equal(r2(after.scenes[1].duration - before.scenes[1].duration), 1.5);
  assert.equal(r2(after.total - before.total), 1.5);
  const bad = timing({ [second]: -1 });
  assert.notEqual(bad.r.status, 0, "a negative lead stops the voice step");
  assert.match(bad.r.stderr, /leads\[".*"\] is -1; it takes 0 to 10 seconds/);
});

test("devices: a page's editing moves are counted, each act's opening is named, and the beat between changes is measured", async () => {
  const { devicesIn, actOpenings, changeRhythm, channelDevices } = await import("../bin/devices.mjs");
  const page = `<style>.card{}</style>
<section data-scene="01-a" data-mood="one" data-transition="wipe"><h2 class="chapter" data-cue="+0" data-anim="fade">One</h2>
  <div class="card big" data-cue="word" data-anim="slam" data-sfx="boom">x</div><figure class="ss-meme" data-meme="buzz" data-cue="w"></figure></section>
<section data-scene="01b-a"><div class="card" data-cue="w">y</div></section>
<section data-scene="02-b" data-mood="two"><h2 class="chapter" data-cue="+0" data-anim="fade">Two</h2><figure class="ss-shot" data-shot="u"></figure></section>
<script>sfx("ding", cueAt("#x"));</script>`;
  const d = devicesIn(page);
  assert.equal(d.get("entrance: fade"), 2);
  assert.equal(d.get("entrance: the theme's"), 2, "a cue with no data-anim takes the theme's entrance");
  assert.equal(d.get("piece: card"), 2);
  assert.equal(d.get("piece: chapter"), 2);
  assert.equal(d.get("meme"), 1);
  assert.equal(d.get("screenshot"), 1);
  assert.equal(d.get("sound: boom"), 1);
  assert.equal(d.get("sound: ding"), 1, "an sfx() call in the script counts");
  assert.equal(d.get("transition: wipe"), 1);
  assert.ok(![...d.keys()].some((k) => k.includes(".card")), "styles are not read as pieces");
  assert.deepEqual(actOpenings(page).map((a) => [a.scene, a.mood, a.piece, a.entrance]), [["01-a", "one", "chapter", "fade"], ["02-b", "two", "chapter", "fade"]],
    "a scene that keeps its mood is not a new act");
  assert.deepEqual(actOpenings('<section data-scene="01-a"><p class="t" data-cue="+0">a</p></section><section data-scene="01b-a"><p class="u" data-cue="+0">b</p></section><section data-scene="02-b"><p class="t" data-cue="+0">c</p></section>').map((a) => a.scene),
    ["01-a", "02-b"], "without moods, a numbered scene with no letter starts an act");
  const metronome = changeRhythm([0, 4, 8, 12, 16, 16.1]);
  assert.equal(metronome.changes, 5, "cues 0.1 s apart are one change");
  assert.equal(metronome.median, 4);
  assert.equal(metronome.regular, 1);
  assert.ok(changeRhythm([0, 1, 7, 8.5, 20]).regular < 0.5, "an uneven beat reads as uneven");
  assert.equal(changeRhythm([3]), null);
  const root = mkdtempSync(join(tmpdir(), "kx-devices-"));
  for (const [name, yt] of [["pub", true], ["draft", false]]) {
    mkdirSync(join(root, "videos", name), { recursive: true });
    writeFileSync(join(root, "videos", name, "scenes.html"), page);
    writeFileSync(join(root, "videos", name, "video.json"), JSON.stringify(yt ? { youtube: { title: "t" } } : {}));
  }
  const prevLocal = process.env.SHIPSHOW_LOCAL, prevVideos = process.env.SHIPSHOW_VIDEOS;
  process.env.SHIPSHOW_LOCAL = join(root, "local"); delete process.env.SHIPSHOW_VIDEOS;
  try { assert.deepEqual([...channelDevices(root).keys()], ["pub"], "only videos made for YouTube count when there are any"); }
  finally { if (prevLocal === undefined) delete process.env.SHIPSHOW_LOCAL; else process.env.SHIPSHOW_LOCAL = prevLocal; if (prevVideos !== undefined) process.env.SHIPSHOW_VIDEOS = prevVideos; }
});

test("build: a scene whose tags do not balance is named, before an extra closing div ends the page early", async () => {
  const { unbalancedTags } = await import("../bin/lib.mjs");
  assert.deepEqual(unbalancedTags('<div id="s06"><div class="phase">a</div></div></div>'), [{ tag: "div", opened: 2, closed: 3, early: true }], "the weight-space split: one close too many");
  assert.deepEqual(unbalancedTags('<div><figure class="ss-meme"><span>x</span></figure>'), [{ tag: "div", opened: 1, closed: 0 }]);
  assert.deepEqual(unbalancedTags('<div><svg viewBox="0 0 2 2"><path d="M0 0"/><polygon points="0,0"/></svg><p>t</p><pre>x</pre><!-- </div> --></div>'), [], "path, polygon and a comment are not counted");
  assert.deepEqual(unbalancedTags("<div></div></div><div>"), [{ tag: "div", opened: 2, closed: 2, early: true }], "a close before its open is caught though the totals match");
  assert.deepEqual(unbalancedTags('<div><svg viewBox="0 0 1 1"/></div>'), [], "a self-closing svg opens nothing");
});

test("music drop: the bed cuts to silence on its cue for its seconds and comes back over half a second; a drop needs a cue", async () => {
  const { dropGain, dropsIn, DROP_IN } = await import("../bin/lib.mjs");
  const drops = [{ at: 10, seconds: 1.5 }];
  assert.equal(dropGain(9, drops), 1, "before the drop the bed plays");
  assert.ok(dropGain(9.98, drops) < 1, "it is cut in the last few hundredths before the word");
  assert.equal(dropGain(10.7, drops), 0, "silent through the drop");
  assert.ok(Math.abs(dropGain(11.5 + DROP_IN / 2, drops) - 0.5) < 1e-9, "half back halfway through the return");
  assert.equal(dropGain(12.5, drops), 1);
  assert.deepEqual(dropsIn([{ id: "03", body: '<div class="x" data-cue="gone" data-at="42.1" data-drop="1.2">x</div><p data-cue="a" data-at="3">y</p>' }]), [{ at: 42.1, seconds: 1.2 }]);
  const stop = (body) => { try { dropsIn([{ id: "03", body }]); return ""; } catch (e) { return e.message; } };
  const prevExit = process.exit; process.exit = (c) => { throw new Error(`exit ${c}`); };
  const prevErr = console.error, said = []; console.error = (m) => said.push(String(m));
  try {
    stop('<div data-drop="1">x</div>');
    stop('<div data-cue="a" data-at="3" data-drop="9">x</div>');
  } finally { process.exit = prevExit; console.error = prevErr; }
  assert.match(said.join("\n"), /data-drop needs a data-cue/);
  assert.match(said.join("\n"), /data-drop is "9"; it takes 0\.3 to 6 seconds/);
});

test("package: chapters come from scene starts, and what YouTube would refuse or ignore is named before anything is written", async () => {
  const { chapters, descriptionText, stamp, youtubeProblems } = await import("../bin/package.mjs");
  const timing = { total: 425.66, scenes: [{ id: "01", start: 0 }, { id: "02", start: 25.8 }, { id: "03", start: 59.1 }, { id: "04", start: 3725.2 }] };
  assert.deepEqual([stamp(0), stamp(59.9), stamp(3725.2)], ["0:00", "0:59", "1:02:05"]);
  const ch = chapters(timing, { "02": "Two", "01": "One", "03": "Three" });
  assert.deepEqual(ch.map((c) => c.title), ["One", "Two", "Three"], "in time order, whatever order video.json lists them");
  const text = descriptionText({ description: ["First.", "Second."], sources: ["A: https://a"], credits: ["Music: made"] }, ch, ["Photo: x"]);
  assert.match(text, /^First\.\n\nSecond\.\n\n0:00 One\n0:25 Two\n0:59 Three\n\nSources\nA: https:\/\/a\n\nCredits\nMusic: made\nPhoto: x$/);
  assert.deepEqual(youtubeProblems({ title: "T", description: text, chapters: ch, total: 425.66 }), []);
  const bad = youtubeProblems({ title: "x".repeat(101), description: "a <b>" + "y".repeat(5000), chapters: ch.slice(1, 3), total: 65 });
  assert.equal(bad.length, 6, bad.join("; "));
  assert.ok(bad.some((p) => /100/.test(p)) && bad.some((p) => /5000/.test(p)) && bad.some((p) => /< and >/.test(p)), "title, length and brackets");
  assert.ok(bad.some((p) => /0:00/.test(p)) && bad.some((p) => /three or more/.test(p)) && bad.some((p) => /lasts 5\.9 s/.test(p)), "first at 0:00, at least three, each ten seconds");
});

test("package: a title carries the person's tag, naming the model that built the video; an essay and an opted-out video do not", async () => {
  const { titleTagProblem } = await import("../bin/package.mjs");
  const tag = "(Explained by {model})";
  assert.match(titleTagProblem("How It Broke", undefined, tag, "feature", "Fable 5.5"), /lacks "\(Explained by Fable 5\.5\)"/);
  assert.equal(titleTagProblem("How It Broke (Explained by Fable 5.5)", undefined, tag, "feature", "Fable 5.5"), null);
  assert.match(titleTagProblem("How It Broke (Explained by Opus 5.5)", undefined, tag, "feature", "Fable 5.5"), /lacks/, "another model's name is refused");
  assert.match(titleTagProblem("How It Broke (Explained by Opus 5.5)", undefined, tag, "feature", undefined), /no "builtBy"/, "no recorded builder, no guess");
  assert.equal(titleTagProblem("My Own Argument", undefined, tag, "essay", undefined), null, "an essay is the author's own");
  assert.equal(titleTagProblem("How It Broke", false, tag, "feature", "Opus 5.5"), null, "false opts one video out");
  assert.match(titleTagProblem("How It Broke", "({model} Investigates)", tag, "feature", "Opus 5.5"), /Opus 5\.5 Investigates/, "the video's own tag wins");
  assert.match(titleTagProblem("Did It? (Opus 5.5 Investigates)", "({model} Investigates)", tag, "feature", "Fable 5.5"), /Fable 5\.5 Investigates/, "a video's own tag names its builder too");
  assert.equal(titleTagProblem("How It Broke", undefined, undefined, "feature", undefined), null, "no tag set, nothing checked");
});

test("package: thumbnail.html first, then up to two Test & Compare variants; none, or a fourth, is refused", async () => {
  const { thumbnailPages } = await import("../bin/package.mjs");
  assert.deepEqual(thumbnailPages(["video.json", "thumbnail.html"]), { pages: ["thumbnail.html"], problem: null });
  assert.deepEqual(thumbnailPages(["thumbnail-c.html", "thumbnail.html", "thumbnail-b.html", "thumbnail-notes.html"]).pages,
    ["thumbnail.html", "thumbnail-b.html", "thumbnail-c.html"], "the main page first, variants in letter order, other names ignored");
  assert.match(thumbnailPages(["thumbnail-b.html"]).problem, /no thumbnail\.html.*thumbnail-b\.html are variants/, "a variant alone is not a thumbnail");
  assert.match(thumbnailPages(["thumbnail.html", "thumbnail-b.html", "thumbnail-c.html", "thumbnail-d.html"]).problem,
    /thumbnail-d\.html: the variants are thumbnail-b\.html and thumbnail-c\.html/, "a fourth page is refused by name");
  assert.match(thumbnailPages(["thumbnail.html", "thumbnail-x.html"]).problem, /thumbnail-x\.html/, "only b and c are variants, so a stray letter is never uploaded");
});

test("package: up to two test titles beside the title, each held to YouTube's limits and the person's tag", async () => {
  const { testTitles } = await import("../bin/package.mjs");
  const tag = (t) => (t.endsWith("(Explained by Opus 5.5)") ? null : 'lacks "(Explained by Opus 5.5)"');
  const ok = testTitles({ title: "A (Explained by Opus 5.5)", testTitles: ["B (Explained by Opus 5.5)", "C (Explained by Opus 5.5)"] }, tag);
  assert.deepEqual(ok, { titles: ["A (Explained by Opus 5.5)", "B (Explained by Opus 5.5)", "C (Explained by Opus 5.5)"], problems: [] });
  assert.deepEqual(testTitles({ title: "A (Explained by Opus 5.5)" }, tag).titles, ["A (Explained by Opus 5.5)"], "none set, one title");
  const p = (testTitles) => testTitles.problems.join("\n");
  assert.match(p(testTitles({ title: "A", testTitles: ["B", "C", "D"] }, () => null)), /4 titles to test; .* at most 3/);
  assert.match(p(testTitles({ title: "A", testTitles: ["A"] }, () => null)), /repeats a title/);
  assert.match(p(testTitles({ title: "A", testTitles: ["x".repeat(101)] }, () => null)), /101 characters/);
  assert.match(p(testTitles({ title: "A", testTitles: ["a <b>"] }, () => null)), /< or >/);
  assert.match(p(testTitles({ title: "A (Explained by Opus 5.5)", testTitles: ["B"] }, tag)), /test title "B": lacks/, "a variant carries the tag too");
});

test("package: every linked GitHub repo, and a warning for one viewers cannot open", async () => {
  const { githubRepos, repoWarnings } = await import("../bin/package.mjs");
  const text = "Code: https://github.com/latent-variable/doom-weights. Also github.com/latent-variable/doom-weights/blob/main/README.md, " +
    "https://github.com/jacebrowning/memegen.git and https://github.com/features/copilot";
  assert.deepEqual(githubRepos(text), ["latent-variable/doom-weights", "jacebrowning/memegen"], "once each; .git and a trailing full stop dropped; GitHub's own pages skipped");
  const vis = { "latent-variable/doom-weights": "PRIVATE", "jacebrowning/memegen": "PUBLIC" };
  const warned = repoWarnings(githubRepos(text), (r) => vis[r] ?? null);
  assert.equal(warned.length, 1, "the public repo is not warned about");
  assert.match(warned[0], /doom-weights is private: make it public before the upload/);
  assert.match(repoWarnings(["a/b"], () => null)[0], /could not check that it is public/, "an unknown is said, never passed silently");
});

test("package: a clone or invented voice must be named in sources.md, so credits never describe an earlier voice", async () => {
  const { voiceCreditProblem, creditsProblem } = await import("../bin/package.mjs");
  const { missingLocalFiles } = await import("../bin/lib.mjs");
  const tdir = mkdtempSync(join(tmpdir(), "kx-thumb-"));
  mkdirSync(join(tdir, "assets"));
  writeFileSync(join(tdir, "assets", "here.png"), "");
  assert.deepEqual(missingLocalFiles('<img src="assets/here.png"><img src="assets/gone.png"><div style="background: url(\'../x.woff2\')"></div><img src="https://a.test/b.png"><img src="data:image/png;base64,AA">', tdir),
    ["assets/gone.png", "../x.woff2"], "local files only, each missing one named");
  assert.deepEqual(missingLocalFiles('<svg><image href="assets/here.png"/><image x="0" xlink:href="assets/svg-gone.png"/><use href="#n"/></svg><a href="notes.html">x</a>', tdir),
    ["assets/svg-gone.png"], "an SVG image's href is a file the scene draws; a link or a use is not");
  // A video showing third-party pictures is not packaged without its credit lines (2026-10-29).
  assert.match(creditsProblem('<figure class="ss-shot" data-shot="https://x.test/a"></figure>', false), /npm run review first/);
  assert.match(creditsProblem('<figure class="ss-portrait" data-commons="File:A.jpg"></figure>', false), /npm run review first/);
  assert.equal(creditsProblem('<figure class="ss-shot" data-shot="https://x.test/a"></figure>', true), null, "the file is there");
  assert.match(creditsProblem('<figure class="ss-shot" data-shot="https://x.test/a"></figure>', true, true), /older than scenes\.html/, "written before the scenes last changed");
  assert.equal(creditsProblem('<figure class="ss-meme" data-meme="pigeon"></figure>', false), null, "memes are credited from video.json, not review");
  const builtIn = { eve: "vctk/p361.wav" };
  assert.match(voiceCreditProblem({ engine: "drama", voice: "narrator-uk" }, "an energetic American voice (`eth-narrator`)", builtIn), /never names the voice "narrator-uk"/);
  assert.equal(voiceCreditProblem({ engine: "drama", voice: "narrator-uk" }, "`local/voices/narrator-uk.wav`, an invented voice", builtIn), null);
  assert.match(voiceCreditProblem({ engine: "drama", voice: "lino" }, "lino-long is his clone", builtIn), /"lino"/, "a longer name is not a mention");
  assert.equal(voiceCreditProblem({ engine: "omnivoice", voice: "eve" }, "", builtIn), null, "a built-in voice");
  assert.equal(voiceCreditProblem({ voice: "af_heart" }, "", builtIn), null, "Kokoro");
});

test("drawled: the voice step flags a sentence dragged apart, with the same rule as bin/hearback.py", async () => {
  const { drawled } = await import("../bin/lib.mjs");
  assert.equal(drawled([{ words: [{ w: "Like", at: 32.97 }, { w: "animals.", at: 35.95 }] }]), '3.0 s between "Like" and "animals."');
  assert.equal(drawled([{ words: [{ w: "Like", at: 23.1 }, { w: "animals.", at: 23.24 }] }]), null, "said well");
  assert.equal(drawled([{ words: [{ w: "Wait.", at: 1 }] }, { words: [{ w: "Fortran?", at: 4.5 }] }]), null, "a pause between sentences is a beat");
  assert.equal(drawled(undefined), null, "a take with no word times is not judged");
});

test("beatsAfter: a blank line between two lines marks the sentence before it; edges, doubled blanks and prose do not", async () => {
  const { beatsAfter } = await import("../bin/lib.mjs");
  assert.deepEqual([...beatsAfter("One. Two.\n\nThree.\nFour.")], [1], "the blank line follows sentence 2 (index 1)");
  assert.deepEqual([...beatsAfter("[dry] One.\n\n\n[deadpan] Two.")], [0], "two blank lines are one beat");
  assert.deepEqual([...beatsAfter("\nOne.\nTwo.\n")], [], "a blank line at either edge is not a beat");
  assert.deepEqual([...beatsAfter("One.\nTwo.")], [], "no blank line, no beat");
});

test("a blank line in a script leaves video.json beat seconds between the two takes, and nothing else moves", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const cfg = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  writeFileSync(join(dir, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice", beat: 1.2 }));
  const file = join(dir, "script", "01-intro.txt");
  const voiced = (text) => {
    writeFileSync(file, text);
    const r = voiceRun(dir, local, py);
    assert.equal(r.status, 0, r.stderr);
    return JSON.parse(readFileSync(join(dir, "timing.json"), "utf8"));
  };
  const lines = ["This is the first scene.", "Each sentence is voiced on its own."];
  const before = voiced(lines.join("\n") + "\n"), after = voiced(lines.join("\n\n") + "\n");
  const r2 = (x) => Math.round(x * 100) / 100;
  const [a, b] = [before.scenes[0].sentences, after.scenes[0].sentences];
  assert.equal(a.length, 2, "two sentences either way");
  assert.equal(b[0].start, a[0].start, "the first line does not move");
  assert.equal(r2(b[1].start - a[1].start), 1.2, "the second line comes a beat later");
  assert.equal(r2(after.total - before.total), 1.2);
  assert.deepEqual(after.scenes[0].sentences.map((x) => x.text), before.scenes[0].sentences.map((x) => x.text), "the blank line is never spoken or captioned");
});

test("pauses add a beat after one scene: that scene grows, later scenes move by it, earlier ones do not", () => {
  const dir = newVideo(), local = fakeLocal(), py = fakeWorker();
  const cfg = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  const timing = (pauses) => {
    writeFileSync(join(dir, "video.json"), JSON.stringify({ ...cfg, engine: "omnivoice", pauses }));
    const r = voiceRun(dir, local, py);
    return { r, t: r.status === 0 ? JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")) : null };
  };
  const before = timing({}).t;
  assert.ok(before.scenes.length >= 2, "the template has at least two scenes");
  const first = before.scenes[0].id;
  const after = timing({ [first]: 1.5 }).t;
  const r2 = (x) => Math.round(x * 100) / 100;
  assert.equal(r2(after.scenes[0].duration - before.scenes[0].duration), 1.5, "the paused scene is 1.5 s longer");
  assert.deepEqual(after.scenes[0].sentences, before.scenes[0].sentences, "its sentences do not move");
  assert.equal(r2(after.scenes[1].start - before.scenes[1].start), 1.5, "the next scene starts 1.5 s later");
  assert.equal(r2(after.total - before.total), 1.5);
  const bad = timing({ [first]: "long" });
  assert.notEqual(bad.r.status, 0, "a pause that is not a number stops the voice step");
  assert.match(bad.r.stderr, /pauses\[".*"\] is "long"; it takes 0 to 10 seconds/);
});

test("every CLI and hook runs from a path with a space or through a symlink, never skipping its body to exit 0 (#96)", () => {
  // A file URL escapes a space ("%20") and a symlink is another path to the same file: a guard that compared either way
  // skipped the whole script and exited 0 having done nothing. Each one here is run where it would have, and must do its job.
  const root = mkdtempSync(join(tmpdir(), "kx-entry-"));
  const real = join(root, "sp ace é");
  mkdirSync(join(real, ".claude"), { recursive: true });
  cpSync(join(REPO, "bin"), join(real, "bin"), { recursive: true });
  cpSync(join(REPO, ".claude", "hooks"), join(real, ".claude", "hooks"), { recursive: true });
  symlinkSync(real, join(root, "link"));
  const run = (file, args = [], input = "") => spawnSync(process.execPath, [file, ...args], { input, encoding: "utf8", env: { ...process.env, CLAUDE_PROJECT_DIR: real, CLAUDE_PROJECTS_DIR: root } });
  for (const base of [real, join(root, "link")]) {
    const said = (r) => `${r.status} ${r.stdout}${r.stderr}`;
    let r = run(join(base, "bin", "package.mjs"));
    assert.match(said(r), /^1 [\s\S]*name a video folder/, `package.mjs from ${base}`);
    r = run(join(base, "bin", "overlap.mjs"));
    assert.match(said(r), /^2 [\s\S]*usage: node bin\/overlap\.mjs/, `overlap.mjs from ${base}`);
    r = run(join(base, "bin", "sounds.mjs"));
    assert.match(said(r), /usage: node bin\/sounds\.mjs/, `sounds.mjs from ${base}`);
    r = run(join(base, "bin", "usage.mjs"), ["--bogus"]);
    assert.equal(r.status, 2, `usage.mjs from ${base}: ${said(r)}`);
    r = run(join(base, ".claude", "hooks", "guard-bash.mjs"), [], JSON.stringify({ tool_input: { command: "rm x" }, cwd: real }));
    assert.match(said(r), /^2 [\s\S]*Blocked: rm deletes files/, `guard-bash.mjs from ${base}`);
    r = run(join(base, ".claude", "hooks", "protect-files.mjs"), [], JSON.stringify({ tool_input: { file_path: "package-lock.json" }, cwd: real }));
    assert.match(said(r), /^2 [\s\S]*written by npm/, `protect-files.mjs from ${base}`);
  }
});

test("timeline: every step records how long it took, and the summary reads voicing per narration minute and render against real time (D86)", async () => {
  const { recordStep, readTimeline } = await import("../bin/lib.mjs");
  const { summarize, rate } = await import("../bin/timeline.mjs");
  const dir = mkdtempSync(join(tmpdir(), "kx-time-"));
  assert.deepEqual(readTimeline(dir), [], "nothing timed yet");
  recordStep(dir, "build", Date.now() - 1500, { scenes: 3, video: 60 });
  const [row] = readTimeline(dir);
  assert.equal(row.step, "build");
  assert.ok(row.seconds >= 1.4 && row.seconds < 5, `seconds measured from the start: ${row.seconds}`);
  assert.equal(row.scenes, 3);
  writeFileSync(join(dir, "review", "timeline.jsonl"), [
    { step: "voice", at: "2026-10-29T20:00:00Z", seconds: 1103, voiced: 39, takes: 39, rounds: 78, audio: 937 },
    { step: "build", at: "2026-10-29T20:20:00Z", seconds: 40 },
    { step: "render", at: "2026-10-29T20:21:00Z", seconds: 700, video: 937 },
    { step: "voice", at: "2026-10-29T21:00:00Z", seconds: 9, voiced: 0, takes: 39, rounds: 0, audio: 937 },
  ].map((r) => JSON.stringify(r)).join("\n") + "\nnot json\n");
  const sum = summarize(readTimeline(dir));
  assert.deepEqual(sum.steps.map((s) => [s.step, s.runs]), [["voice", 2], ["build", 1], ["render", 1]], "pipeline order; a bad line is skipped");
  assert.equal(sum.steps[0].median, 556);
  assert.equal(sum.rebuild, null, "the last voice has no build or render after it, so no rebuild is claimed");
  const done = summarize([...readTimeline(dir), { step: "build", at: "2026-10-29T21:01:00Z", seconds: 4 }, { step: "render", at: "2026-10-29T21:02:00Z", seconds: 690, video: 937 }]);
  assert.equal(done.rebuild, 703, "the last voice, then the build and render after it");
  assert.match(rate({ step: "voice", seconds: 1103, voiced: 39, takes: 39, rounds: 78, audio: 937 }), /^71 s per narration minute, 2\.0 rounds a take/);
  assert.match(rate({ step: "voice", seconds: 9, voiced: 0, takes: 39, rounds: 0, audio: 937 }), /nothing voiced again/);
  assert.equal(rate({ step: "render", seconds: 700, video: 937 }), "1.34x real time");
});

test("build stops on a picture a scene draws that is not there, naming it (a generated image is not committed, D87)", () => {
  const dir = newVideo();
  writeFileSync(join(dir, "scenes.html"), `<section data-scene="01-intro"><img src="assets/gen/earth.png" alt=""><img src='assets/gen/fossil.png' alt=""><svg><rect clip-path="url(#c)"/></svg><img src="https://a.test/x.png"></section>`);
  writeFileSync(join(dir, "timing.json"), JSON.stringify({ total: 3, scenes: [{ id: "01-intro", start: 0, duration: 3, sentences: [{ text: "Hi.", start: 0.5, duration: 1 }] }] }));
  let r = spawnSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { encoding: "utf8" });
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /draws files that are not here[\s\S]*assets\/gen\/earth\.png/);
  assert.match(r.stderr, /assets\/gen\/fossil\.png/, "a single-quoted src is read too");
  assert.doesNotMatch(r.stderr, /#c|a\.test/, "in-page references and web addresses are not files");
  mkdirSync(join(dir, "assets", "gen"), { recursive: true });
  writeFileSync(join(dir, "assets", "gen", "earth.png"), "");
  writeFileSync(join(dir, "assets", "gen", "fossil.png"), "");
  r = spawnSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { encoding: "utf8" });
  assert.doesNotMatch(r.stderr, /draws files that are not here/, r.stderr);
});

// The shared take cache (DESIGN D106). A fake worker whose every take is different (random samples) and whose Drama-style
// turns file records what it was told, so a re-voiced take can be told from a restored one and what a line heard is visible.
const randomWorker = () => {
  const path = join(mkdtempSync(join(tmpdir(), "kx-py-")), "python");
  writeFileSync(path, `#!${process.execPath}
import { appendFileSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { writeWav } from ${JSON.stringify(join(REPO, "bin", "lib.mjs"))};
const spec = JSON.parse(readFileSync(process.argv[3], "utf8"));
const turns = (w) => (w && existsSync(w.replace(/\\.wav$/, ".turns.npz")) ? readFileSync(w.replace(/\\.wav$/, ".turns.npz"), "utf8") : null);
for (const j of spec.jobs) {
  appendFileSync(join(dirname(process.argv[3]), "seen.log"), JSON.stringify({ text: j.text, after: turns(j.after), anchor: turns(j.anchor) }) + "\\n");
  writeWav(j.wav, { rate: 24000, channels: 1, samples: Int16Array.from({ length: 24000 }, () => Math.floor(Math.random() * 2000)) });
  writeFileSync(j.wav.replace(/\\.wav$/, ".turns.npz"), "turns " + Math.random());
  if (j.keyFile) writeFileSync(j.keyFile, j.key);
}
`, { mode: 0o755 });
  return path;
};
const seenBy = (dir) => existsSync(join(dir, "assets", "seen.log")) ? readFileSync(join(dir, "assets", "seen.log"), "utf8").trim().split("\n").map((l) => JSON.parse(l)) : [];
/** The video in `dir` as a fresh checkout would have it: its script and settings, no assets, no timing. */
const checkout = (dir) => {
  const copy = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(dir, copy, { recursive: true, filter: (src) => !["assets", "timing.json", "index.html"].includes(src.slice(dir.length + 1)) });
  return copy;
};
const takesOf = (dir) => {
  const v = join(dir, "assets", "voice");
  return Object.fromEntries(readdirSync(v).sort().map((f) => [f, readFileSync(join(v, f)).toString("hex")]));
};
const cached = (cache) => ({ SHIPSHOW_TAKES_CACHE: cache });
const voiceIn = (dir, local, py, cache, ...args) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, ...args], {
  encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, HYPERFRAMES_PYTHON: py, ...cached(cache) },
});

test("a fresh checkout of a voiced video voices nothing and gets the same takes; an edited sentence voices only itself", () => {
  const a = newVideo(), local = fakeLocal(), py = randomWorker(), cache = mkdtempSync(join(tmpdir(), "kx-takes-"));
  let r = voiceIn(a, local, py, cache, "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  assert.equal(seenBy(a).length, 4, "the template's four sentences were voiced in A");

  // B is A without its assets: a new worktree. Its takes come from the cache, none from the worker.
  const b = checkout(a);
  assert.equal(existsSync(join(b, "assets")), false);
  r = voiceIn(b, local, py, cache, "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /restored 4 take\(s\) from the shared take cache/);
  assert.match(r.stdout, /every sentence already voiced/);
  assert.equal(seenBy(b).length, 0, "nothing was voiced in B");
  assert.deepEqual(takesOf(b), takesOf(a), "every take and its key are the bytes A had");

  // Editing one sentence in B re-voices that sentence alone; the other three are the takes A had.
  const text = readFileSync(join(b, "script", "02-idea.txt"), "utf8");
  writeFileSync(join(b, "script", "02-idea.txt"), text.replace("A box appears", "A square appears"));
  r = voiceIn(b, local, py, cache, "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(seenBy(b).map((x) => x.text), ["A square appears when the voice says box."]);
  const was = takesOf(a), now = takesOf(b);
  assert.equal(now["01-intro-01.wav"], was["01-intro-01.wav"]);
  assert.equal(now["01-intro-02.wav"], was["01-intro-02.wav"]);
  assert.equal(now["02-idea-01.wav"], was["02-idea-01.wav"]);
  assert.notEqual(now["02-idea-02.wav"], was["02-idea-02.wav"], "the edited sentence is a new take");

  // A third checkout with the edit finds the new take in the cache too: both versions are kept, neither replaces the other.
  const c = checkout(b);
  r = voiceIn(c, local, py, cache, "--engine", "omnivoice");
  assert.match(r.stdout, /restored 4 take\(s\)/);
  assert.deepEqual(takesOf(c), takesOf(b));
  r = voiceIn(checkout(a), local, py, cache, "--engine", "omnivoice");
  assert.match(r.stdout, /restored 4 take\(s\)/, "the unedited script still finds all four");

  // A take is found by its key, not its file name: a sentence inserted ahead renumbers the rest, and they are still restored.
  const d = checkout(a);
  writeFileSync(join(d, "script", "02-idea.txt"), "Brand new opening. " + readFileSync(join(d, "script", "02-idea.txt"), "utf8"));
  r = voiceIn(d, local, py, cache, "--engine", "omnivoice");
  assert.match(r.stdout, /restored 4 take\(s\)/);
  assert.deepEqual(seenBy(d).map((x) => x.text), ["Brand new opening."]);
  assert.equal(takesOf(d)["02-idea-03.wav"], was["02-idea-02.wav"], "the renumbered sentence is the take it was");
});

test("the take cache is off with SHIPSHOW_TAKES_CACHE=off, and a take is not reused under another voice or speed", () => {
  const a = newVideo(), local = fakeLocal(), py = randomWorker(), cache = mkdtempSync(join(tmpdir(), "kx-takes-"));
  voiceIn(a, local, py, cache, "--engine", "omnivoice");
  const b = checkout(a);
  let r = voiceIn(b, local, py, cache, "--engine", "omnivoice", "--speed", "1.1");
  assert.equal(seenBy(b).length, 4, "a new speed is a new key: the cached takes do not match");
  const c = checkout(a);
  r = voiceIn(c, local, py, "off", "--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  assert.equal(seenBy(c).length, 4, "off voices everything");
  assert.doesNotMatch(r.stdout, /restored/);
});

test("a drama line voiced again in a fresh checkout hears the same neighbours it would have in the old one (D83)", () => {
  const a = newVideo(), local = fakeLocal(), py = randomWorker(), cache = mkdtempSync(join(tmpdir(), "kx-takes-"));
  const run = (dir) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama", "--voice", "mine"], {
    encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, HYPERFRAMES_PYTHON: "/nonexistent", ...cached(cache) },
  });
  writeFileSync(join(a, "script", "01-intro.txt"), "One line.\nAnother line.\n");
  writeFileSync(join(a, "script", "02-idea.txt"), "A third line.\nA fourth line.\n");
  assert.equal(run(a).status, 0);
  const turnsA = (f) => readFileSync(join(a, "assets", "voice", f), "utf8");
  assert.equal(seenBy(a).length, 4);

  const b = checkout(a);
  let r = run(b);
  assert.match(r.stdout, /restored 4 take\(s\)/);
  assert.equal(seenBy(b).length, 0, "no line is voiced again in B");
  assert.equal(existsSync(join(b, "assets", "voice", "02-idea-r01.turns.npz")), true, "the turns each line hears come back with its take");

  // The third line is edited: it hears the take before it and the first take; the fourth line hears the new third take.
  writeFileSync(join(b, "script", "02-idea.txt"), "A third line, changed.\nA fourth line.\n");
  r = run(b);
  assert.equal(r.status, 0, r.stderr);
  const seen = seenBy(b);
  assert.equal(seen.length, 2);
  assert.deepEqual(seen.map((line) => line.text), ["A third line, changed.", "A fourth line."]);
  assert.equal(seen[0].after, turnsA("01-intro-r02.turns.npz"), "the edited third line heard the take before it, A's own");
  assert.equal(seen[0].anchor, turnsA("01-intro-r01.turns.npz"), "and the video's first take");
  assert.equal(seen[1].after, readFileSync(join(b, "assets", "voice", "02-idea-r01.turns.npz"), "utf8"), "the fourth line heard the new third take");
  assert.equal(seen[1].anchor, turnsA("01-intro-r01.turns.npz"), "it kept hearing the video's first take");
});

test("render: HyperFrames streams multi-worker capture by default, and a user-set value wins", async () => {
  const { renderEnv } = await import("../bin/lib.mjs");
  assert.equal(renderEnv({}).HF_CAPTURE_PARALLEL_STREAM, "true");
  assert.equal(renderEnv({ HF_CAPTURE_PARALLEL_STREAM: "" }).HF_CAPTURE_PARALLEL_STREAM, "true");
  assert.equal(renderEnv({ HF_CAPTURE_PARALLEL_STREAM: "false" }).HF_CAPTURE_PARALLEL_STREAM, "false");
  assert.equal(renderEnv({ PATH: "/x" }).PATH, "/x");
});
