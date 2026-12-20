import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, utimesSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { pageProblem } from "../bin/lib.mjs";

// A video folder whose last build wrote index.html at t=1000s; each input is then dated by hand.
function video(times) {
  const dir = mkdtempSync(join(tmpdir(), "shipshow-stale-"));
  mkdirSync(join(dir, "script"));
  const files = { "video.json": "{}", "scenes.html": "<section></section>", "timing.json": "{}", "script/01-intro.txt": "Hello.", "index.html": "<html></html>" };
  for (const [f, body] of Object.entries(files)) writeFileSync(join(dir, f), body);
  for (const [f, t] of Object.entries(times)) utimesSync(join(dir, f), t, t);
  return dir;
}

const FRESH = { "video.json": 900, "scenes.html": 900, "timing.json": 900, "script/01-intro.txt": 900, "index.html": 1000 };

test("a page built from the current inputs is the one render and package use (#259)", () => {
  assert.equal(pageProblem(video(FRESH)), null);
});

test("a scene edited after the last build makes the page stale, so render refuses it (#259)", () => {
  // the failed build left index.html from before the new ding was written into the scene
  const problem = pageProblem(video({ ...FRESH, "script/01-intro.txt": 1100 }));
  assert.match(problem, /script\/01-intro\.txt changed after index\.html was built/);
  assert.match(problem, /node bin\/build\.mjs first/);
});

test("no page at all is named as a missing build, not a render of nothing (#259)", () => {
  const bare = mkdtempSync(join(tmpdir(), "shipshow-stale-"));
  assert.equal(pageProblem(bare), "no index.html yet: node bin/build.mjs first");
});
