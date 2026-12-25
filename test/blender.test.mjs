// Blender scenes (bin/blender.mjs, D121). No Blender needed: SHIPSHOW_BLENDER points at a stand-in that answers
// --version and draws grey pieces with ffmpeg, so the tests cover the build around it. The last test runs the real one
// when it is installed.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { blenderIn, lookTimes, parseBeats, pinPath, rgb, sceneKey, scriptInputs, themeColors } from "../bin/blender.mjs";
import { REPO } from "../bin/lib.mjs";

const FAKE = `#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { appendFileSync, readFileSync } from "node:fs";
import { join } from "node:path";
if (process.argv[2] === "--version") { console.log("Blender " + (process.env.FAKE_VERSION || "5.3.0")); process.exit(0); }
const job = JSON.parse(readFileSync(process.argv.at(-1), "utf8"));
appendFileSync(process.env.FAKE_LOG, JSON.stringify(job) + "\\n");
if (process.env.FAKE_SHADOWS) console.log("Error: Shadow buffer full, may result in missing shadows and lower performance. (4705 / 2048)");
if (process.env.FAKE_FAIL) { console.log("Error: the script makes no camera"); process.exit(3); }
const frames = Math.round(job.length * job.fps);
for (let i = 0; i < Math.ceil(frames / job.fps); i++) {
  const n = Math.min(job.fps, frames - i * job.fps);
  spawnSync("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "color=gray:size=64x36:rate=30:duration=" + n / 30, join(job.pieces, String(i).padStart(4, "0") + ".mp4")]);
}
const track = Array.from({ length: frames }, (_, i) => [100 + i, 200, 1]);
console.log("SS " + JSON.stringify({ done: true, engine: "EEVEE", samples: 16, frames, drawn: frames, build: 0, draw: 1, memory: 0.1, pins: { lid: track } }));
`;

/** A video of two scenes, one with a Blender figure, voiced on paper. */
function video({ figure = 'data-blender="blender/box.py" data-beats="open: opens; end: +3"', label = "", second = "" } = {}) {
  const root = mkdtempSync(join(tmpdir(), "ss-blender-test-")), dir = join(root, "demo");
  for (const d of ["script", "blender"]) mkdirSync(join(dir, d), { recursive: true });
  writeFileSync(join(root, "fake.mjs"), FAKE);
  chmodSync(join(root, "fake.mjs"), 0o755);
  writeFileSync(join(root, "log"), "");
  writeFileSync(join(dir, "video.json"), JSON.stringify({ title: "Demo", theme: "paper", sfx: false }));
  writeFileSync(join(dir, "script", "01-box.txt"), "The box opens now.\n");
  writeFileSync(join(dir, "script", "02-after.txt"), "Then it rests.\n");
  writeFileSync(join(dir, "blender", "box.py"), "from ss3d import *\nfrom parts import lid\n\ndef build(shot):\n    shot.file(\"wood.txt\")\n");
  writeFileSync(join(dir, "blender", "parts.py"), "lid = 1\n");
  writeFileSync(join(dir, "blender", "wood.txt"), "oak");
  writeFileSync(join(dir, "scenes.html"), `<section data-scene="01-box"><figure class="ss-blender" ${figure}></figure>${label}</section>\n<section data-scene="02-after"><p>rest</p>${second}</section>`);
  writeFileSync(join(dir, "timing.json"), JSON.stringify({ total: 7, scenes: [
    { id: "01-box", start: 0, duration: 4, sentences: [{ text: "The box opens now.", start: 1, duration: 2 }] },
    { id: "02-after", start: 4, duration: 3, sentences: [{ text: "Then it rests.", start: 4.5, duration: 2 }] }] }));
  const run = (tool, args = [], env = {}) => spawnSync(process.execPath, [join(REPO, "bin", tool), dir, ...args], { encoding: "utf8",
    env: { ...process.env, SHIPSHOW_BLENDER: join(root, "fake.mjs"), SHIPSHOW_BLENDER_CACHE: join(root, "cache"), SHIPSHOW_PICTURES_CACHE: "off", SHIPSHOW_LOCAL: join(root, "local"), FAKE_LOG: join(root, "log"), ...env } });
  const jobs = () => readFileSync(join(root, "log"), "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l));
  return { root, dir, run, jobs, page: () => readFileSync(join(dir, "index.html"), "utf8") };
}

test("a Blender scene gets its length and beats from the voice, and its clip runs on the page's clock", () => {
  const v = video();
  const r = v.run("build.mjs");
  assert.equal(r.status, 0, r.stderr);
  const [job] = v.jobs();
  assert.equal(job.length, 4);
  assert.deepEqual(job.beats, { open: 1.65, end: 3 });
  assert.equal(job.quality, "draft");
  assert.equal(job.colors.bg.length, 3);
  assert.match(v.page(), /<video class="clip ss-blender-img"[^>]*data-start="0"[^>]*data-duration="3.99"/);
  assert.deepEqual(blenderIn(v.page()).map((x) => [x.scene, x.quality, x.beats]), [["01-box", "draft", [{ name: "open", at: 1.65 }, { name: "end", at: 3 }]]]);
});

test("it is drawn once: again only when the script, what it reads, a beat or the quality changes", () => {
  const v = video();
  const build = (...a) => assert.equal(v.run("build.mjs", a).status, 0);
  build(); build();
  assert.equal(v.jobs().length, 1);
  writeFileSync(join(v.dir, "blender", "parts.py"), "lid = 2\n"); build();
  writeFileSync(join(v.dir, "blender", "wood.txt"), "elm"); build();
  assert.equal(v.jobs().length, 3);
  const t = JSON.parse(readFileSync(join(v.dir, "timing.json"), "utf8"));
  t.scenes[0].sentences[0].start = 1.2;
  writeFileSync(join(v.dir, "timing.json"), JSON.stringify(t)); build();
  assert.equal(v.jobs().length, 4);
  build("--final");
  assert.equal(v.jobs().at(-1).width, 1920);
  build();   // a draft page takes the final drawing that is already there
  assert.equal(v.jobs().length, 5);
  assert.equal(blenderIn(v.page())[0].quality, "final");
});

test("a full render refuses a page that holds a draft", () => {
  const v = video();
  assert.equal(v.run("build.mjs").status, 0);
  const r = v.run("render.mjs");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /draft Blender scenes \(01-box\).*--final/s);
});

test("no Blender: a draft builds with a card and says so, a final stops, and a video without one never asks", () => {
  const v = video({ label: '<div class="ss-pin" data-pin="lid"><b>lid</b></div>' }), none = { SHIPSHOW_BLENDER: join(v.root, "nothing-here") };
  const draft = v.run("build.mjs", [], none);
  assert.equal(draft.status, 0, draft.stderr);
  assert.match(draft.stderr, /not a Blender that runs; a card stands in/);
  assert.match(v.page(), /ss-blender-missing/);
  const final = v.run("build.mjs", ["--final"], none);
  assert.notEqual(final.status, 0);
  assert.match(final.stderr, /scene 01-box: data-blender="blender\/box.py".*not a Blender that runs/);
  assert.match(v.run("build.mjs", ["--final"], { FAKE_VERSION: "4.5.1" }).stderr, /Blender 4\.5\.1 is too old/);
  const plain = video({ figure: "" });
  assert.equal(plain.run("build.mjs", ["--final"], none).status, 0);
});

test("a script that fails stops the build with the scene and what Blender said, and keeps nothing", () => {
  const v = video();
  const r = v.run("build.mjs", [], { FAKE_FAIL: "1" });
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /scene 01-box.*the script makes no camera/s);
  assert.deepEqual(readdirSync(join(v.root, "cache")).filter((f) => f.endsWith(".mp4")), []);
  assert.equal(v.run("build.mjs").status, 0, "the turn is given up after a failure");
});

test("Blender running out of shadow memory is said out loud, naming the scene", () => {
  const r = video().run("build.mjs", [], { FAKE_SHADOWS: "1" });
  assert.equal(r.status, 0);
  assert.match(r.stderr, /scene 01-box.*ran out of shadow memory/);
});

test("a label follows its pin; the shot's last frame can come back in a later scene, its pins with it", () => {
  const v = video({ label: '<div class="ss-pin" data-pin="lid"><b>lid</b></div>', second: '<figure class="ss-blender" data-blender-last="01-box"></figure><div class="ss-pin" data-pin="lid"><b>again</b></div>' });
  const r = v.run("build.mjs");
  assert.equal(r.status, 0, r.stderr);
  assert.match(v.page(), /data-pin="lid" data-pin-from="0" data-pin-path="0,100,200,1 119,219,200,1"/);
  assert.match(v.page(), /data-pin="lid" data-pin-from="0" data-pin-path="0,219,200,1"/);
  const png = v.page().match(/src="(assets\/blender\/[^"]+-last\.png)"/)[1];
  assert.ok(existsSync(join(v.dir, png)));
  const bad = video({ label: '<div data-pin="hinge"></div>' });
  assert.match(bad.run("build.mjs").stderr, /data-pin="hinge", but blender\/box\.py pins lid/);
});

test("mistakes name the scene: a word never said, a missing script, a malformed beat", () => {
  for (const [figure, why] of [
    ['data-blender="blender/box.py" data-beats="open: shuts"', /beat "open": data-cue="shuts"/],
    ['data-blender="blender/none.py"', /no such script/],
    ['data-blender="blender/box.py" data-beats="open"', /a beat is "name: word"/],
    ['data-blender="blender/box.py" data-cue="opens" data-beats="early: +0.5"', /beat "early" comes before the figure/],
  ]) {
    const r = video({ figure }).run("build.mjs");
    assert.notEqual(r.status, 0);
    assert.match(r.stderr, why);
    assert.match(r.stderr, /scene 01-box/);
  }
});

test("a changed script, or a picture it reads, makes the built page out of date", () => {
  for (const [file, at] of [["parts.py", "blender/parts.py"], ["label.png", "label.png"]]) {
    const v = video(), shot = join(v.dir, "blender", readdirSync(join(v.dir, "blender")).find((f) => f !== "parts.py" && f.endsWith(".py")));
    writeFileSync(join(v.dir, "label.png"), "x");
    writeFileSync(shot, readFileSync(shot, "utf8") + '\n# shot.file("../label.png")\n');
    assert.equal(v.run("build.mjs", ["--final"]).status, 0);
    spawnSync("touch", ["-t", "203001010000", join(v.dir, at)]);
    assert.ok(v.run("render.mjs").stderr.includes(`${file} changed after index.html was built`), at);
  }
});

test("one drawing at a time: many drawings each get a turn, alone, and a killed one gives its turn up", async () => {
  const dir = mkdtempSync(join(tmpdir(), "ss-turn-")), log = join(dir, "log"), lock = join(dir, "turn");
  const code = `import sys, time; sys.path.insert(0, ${JSON.stringify(join(REPO, "kit", "blender"))}); sys.dont_write_bytecode = True
import ss_turn; ss_turn.take(${JSON.stringify(lock)}); f = open(${JSON.stringify(log)}, "a")
f.write("in "); f.flush(); time.sleep(float(sys.argv[1])); f.write("out "); f.flush()`;
  const start = (seconds) => spawn("python3", ["-c", code, String(seconds)]);
  const ended = (p) => new Promise((ok) => p.on("close", ok));
  const first = start(60);
  while (!existsSync(log) || readFileSync(log, "utf8") !== "in ") await new Promise((r) => setTimeout(r, 20));
  const rest = Array.from({ length: 8 }, () => start(0.02)), said = [];
  rest[0].stdout.on("data", (d) => said.push(String(d)));
  const codes = Promise.all(rest.map(ended));
  while (!said.length) await new Promise((r) => setTimeout(r, 20));
  first.kill("SIGKILL");
  assert.deepEqual(await codes, Array(8).fill(0));
  assert.match(said.join(""), /"waiting": true/);
  assert.equal(readFileSync(log, "utf8"), "in " + "in out ".repeat(8));
});

test("the small parts: beats, colours, pin paths, when to look, what a script reads", () => {
  assert.deepEqual(parseBeats("a: one; b-2: two#2 ;"), [["a", "one"], ["b-2", "two#2"]]);
  assert.throws(() => parseBeats("a: x; a: y"), /twice/);
  assert.deepEqual([rgb("#fff"), rgb("#000000"), rgb("rgb(255, 0, 51)"), rgb("linear-gradient(#fff, #000)")], [[1, 1, 1], [0, 0, 0], [1, 0, 0.2], null]);
  assert.deepEqual(themeColors({ "--bg": "#000", "--accent": "var(--bg)", "--ink": "url(x)" }), { bg: [0, 0, 0], accent: [0, 0, 0] });
  assert.equal(pinPath([[0, 0, 1], [10, 0, 1], [20, 0, 1], [20, 10, 1], [20, 20, 1]]), "0,0,0,1 2,20,0,1 4,20,20,1");
  assert.equal(pinPath([[5, 5, 1]]), "0,5,5,1");
  assert.deepEqual(lookTimes(4, { a: 1 }), [0, 1.7, 2.84, 3.97]);
  const v = video(), script = join(v.dir, "blender", "box.py");
  assert.deepEqual(scriptInputs(script).py.map((f) => f.split("/").pop()), ["box.py", "parts.py"]);
  const scene = { script, length: 4, beats: { a: 1 }, colors: {}, quality: "draft" };
  assert.equal(sceneKey(scene, "5.3.0"), sceneKey({ ...scene }, "5.3.0"));
  assert.notEqual(sceneKey(scene, "5.3.0"), sceneKey(scene, "5.4.0"));
});

test("the kit draws in the real Blender, where it is installed", { skip: !existsSync("/Applications/Blender.app/Contents/MacOS/Blender") || process.env.CI ? "no Blender here" : false }, () => {
  const v = video({ label: '<div class="ss-pin" data-pin="lid"><b>lid</b></div>' });
  writeFileSync(join(v.dir, "blender", "box.py"), `from ss3d import *
def build(shot):
    a = cut(box((2, 2, 2), mat=metal("brass")), cylinder(0.4, 4))
    b = box((2, 2, 0.2), (0, 0, 1.1), paint(shot.color("accent")))
    softbox((-4, -4, 5)); world((1, 1, 1), 0.3)
    cam, lift = camera(50), shot.after("open", 0.5)
    shot.pin("lid", b)
    def frame(t):
        b.location.z = 1.1 + lift(t)
        look(cam, (5, -7, 4), (0, 0, 0.5))
    shot.animate(frame)
`);
  const r = v.run("blender.mjs", ["--at", "0,3"], { SHIPSHOW_BLENDER: "/Applications/Blender.app/Contents/MacOS/Blender" });
  assert.equal(r.status, 0, r.stderr);
  const shots = readdirSync(join(v.dir, "review", "blender")).filter((f) => f.endsWith("s.png"));
  assert.equal(shots.length, 2);
  assert.ok(!readFileSync(join(v.dir, "review", "blender", shots[0])).equals(readFileSync(join(v.dir, "review", "blender", shots[1]))), "the lid moved");
});
