import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readdirSync, renameSync, utimesSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";

// A finished video whose last build wrote index.html at t=1000 s, with its render made after that. Each input is then
// dated by hand, so the test does not depend on how fast the checkout wrote the files. package.mjs is run as a script,
// the way a person runs it, against a fake render in SHIPSHOW_OUT (no HyperFrames, no network).
function video(times, theme = readdirSync(join(REPO, "themes"))[0], builtWith = theme) {
  const root = mkdtempSync(join(tmpdir(), "shipshow-stale-"));
  const dir = join(root, "stale-video");
  mkdirSync(join(dir, "script"), { recursive: true });
  const out = join(root, "out");
  mkdirSync(out);
  const files = {
    "video.json": JSON.stringify({ title: "Stale", theme, youtube: { title: "A stale page", description: "Built, then edited." } }),
    "scenes.html": "<section data-scene=\"01-intro\"></section>",
    "timing.json": JSON.stringify({ total: 5, scenes: [{ id: "01-intro", start: 0, duration: 5, sentences: [] }] }),
    "script/01-intro.txt": "Hello.",
    "index.html": "<html></html>",
    "meta.json": JSON.stringify({ id: "stale-video", name: "Stale", theme: builtWith }),
  };
  for (const [f, body] of Object.entries(files)) writeFileSync(join(dir, f), body);
  writeFileSync(join(out, "stale-video.mp4"), "mp4");
  const dated = { ...Object.fromEntries(Object.keys(files).map((f) => [f, 900])), "index.html": 1000, ...times };
  for (const [f, t] of Object.entries(dated)) utimesSync(join(dir, f), t, t);
  utimesSync(join(out, "stale-video.mp4"), 2000, 2000);
  return { dir, out };
}

function pack(dir, out) {
  // SHIPSHOW_LOCAL points at an empty layer, so this machine's own local/config.json cannot stand in for the case under test
  return spawnSync(process.execPath, [join(REPO, "bin", "package.mjs"), dir], { cwd: REPO, encoding: "utf8", env: { ...process.env, SHIPSHOW_OUT: out, SHIPSHOW_LOCAL: join(out, "..", "local") } });
}

test("package refuses a render of a page built before a scene was edited, even with the timing unchanged (#259)", () => {
  // the failed build refused a new ding: index.html is the last good page, the scene was edited after it
  const { dir, out } = video({ "script/01-intro.txt": 1100 });
  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /not packaged: script\/01-intro\.txt changed after index\.html was built/);
});

test("package refuses a render when a script represented in timing.json was deleted (#270)", () => {
  const { dir, out } = video({});
  const retired = join(dir, "script", "02-retired.txt");
  writeFileSync(retired, "This scene is in the built timing.\n");
  const timing = join(dir, "timing.json");
  writeFileSync(timing, JSON.stringify({ total: 5, scenes: [
    { id: "01-intro", start: 0, duration: 2, sentences: [] },
    { id: "02-retired", start: 2, duration: 3, sentences: [] },
  ] }));
  utimesSync(retired, 900, 900);
  utimesSync(timing, 900, 900);
  renameSync(retired, `${retired}.removed`);
  const now = Date.now() / 1000;
  utimesSync(join(dir, "index.html"), now + 10, now + 10);
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20);

  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /script set does not match timing\.json \(script\/02-retired\.txt is missing\)/);
});

test("package refuses a render when the theme's CSS changed after the page was built (#259)", () => {
  // the theme is in the repo and must not be touched: the page is dated older than the theme, which stands for an edited theme
  const { dir, out } = video({ "index.html": 1000, "video.json": 900 });
  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /themes\/.*\/theme\.css changed after index\.html was built/);
});

test("package refuses a render built with another theme, even when the new theme's CSS predates the page (#263)", () => {
  // video.json now asks for paper; the page was built with shipshow. Paper's CSS is older than the page, so only the recorded theme shows the change
  const now = Date.now() / 1000;
  const { dir, out } = video({ "index.html": now + 10, "video.json": now + 5, "meta.json": now + 5 }, "paper", "shipshow");
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20); // rendered after the page
  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /built with theme shipshow but video\.json asks for paper, so the page is out of date/);
});

test("a YouTube title edited after the render is packaged without a new build or render", () => {
  const now = Date.now() / 1000; // later than the checkout wrote the theme
  const { dir, out } = video({ "index.html": now + 10, "video.json": now + 30 });
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20); // page, then render, then the title
  const r = pack(dir, out);
  assert.doesNotMatch(r.stderr, /out of date|render again/, "the title is read by package itself, so the page is not stale");
  // it got past the freshness checks to the next thing this bare fixture lacks
  assert.match(r.stderr, /no thumbnail\.html/);
});
