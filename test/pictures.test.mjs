// The picture cache (bin/pictures.mjs, D112): a generated picture's <picture>.key names its inputs by repo path and hash, and a
// fresh checkout gets the picture back only while every input still matches. Every case builds its own repo and cache folders.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";
import { picturesCache, restorePictures, storePictures } from "../bin/pictures.mjs";

const sha = (s) => createHash("sha256").update(s).digest("hex");
const put = (f, s) => { mkdirSync(dirname(f), { recursive: true }); writeFileSync(f, s); };
const key = (inputs) => JSON.stringify({ v: 1, tool: "gpubox", recipe: { workflow: "moss-t2i" }, inputs, key: "k" });

/** A checkout holding videos/v's committed prompt files, and nothing generated. */
function checkout(prompt = "a toy buggy on a ramp") {
  const repo = mkdtempSync(join(tmpdir(), "kx-pic-repo-"));
  put(join(repo, "videos/v/generated/car.txt"), prompt);
  return { repo, dir: join(repo, "videos/v") };
}

/** The checkout where the pictures were made: car from a committed prompt, car-night an edit of car, a voice take beside them. */
function made() {
  const c = checkout();
  const a = join(c.dir, "assets");
  put(join(a, "gen/car.png"), "CAR");
  put(join(a, "gen/car.png.key"), key([{ repo_path: "videos/v/generated/car.txt", sha256: sha("a toy buggy on a ramp") }]));
  put(join(a, "gen/car-night.png"), "NIGHT");
  put(join(a, "gen/car-night.png.key"), key([{ repo_path: "videos/v/assets/gen/car.png", sha256: sha("CAR") },
    { path: "/nowhere/downloaded-reference.png", sha256: sha("gone") }]));
  put(join(a, "voice/01.wav"), "TAKE");
  put(join(a, "voice/01.key"), "a take's key is plain text");
  return c;
}

test("a fresh checkout gets back every picture whose inputs still match, an edit after its source", () => {
  const cache = mkdtempSync(join(tmpdir(), "kx-pic-cache-"));
  const old = made();
  assert.equal(storePictures(cache, old.dir, old.repo), 2);
  assert.equal(existsSync(join(cache, "videos/v/voice/01.wav")), false, "takes are D106's, never kept here");

  const fresh = checkout();
  const { restored, stale } = restorePictures(cache, fresh.dir, fresh.repo);
  assert.deepEqual(stale, []);
  assert.deepEqual(restored.sort(), ["gen/car-night.png", "gen/car.png"]);
  assert.equal(readFileSync(join(fresh.dir, "assets/gen/car.png"), "utf8"), "CAR");
  assert.equal(readFileSync(join(fresh.dir, "assets/gen/car-night.png"), "utf8"), "NIGHT");
  assert.ok(existsSync(join(fresh.dir, "assets/gen/car.png.key")), "the key comes back too, so the next worktree can check it");
});

test("a re-prompted picture is not restored, and neither is an edit made from it", () => {
  const cache = mkdtempSync(join(tmpdir(), "kx-pic-cache-"));
  const old = made();
  storePictures(cache, old.dir, old.repo);
  const edited = checkout("a toy buggy at the top of the ramp");
  const { restored, stale } = restorePictures(cache, edited.dir, edited.repo);
  assert.deepEqual(restored, []);
  assert.match(stale.find((s) => s.picture === "gen/car.png").why, /videos\/v\/generated\/car\.txt has changed/);
  assert.match(stale.find((s) => s.picture === "gen/car-night.png").why, /picture of this video that is not here/);
  assert.equal(existsSync(join(edited.dir, "assets/gen/car.png")), false);
});

test("a picture already in the checkout is left alone, and the newer one is what the cache keeps", () => {
  const cache = mkdtempSync(join(tmpdir(), "kx-pic-cache-"));
  const old = made();
  storePictures(cache, old.dir, old.repo);
  writeFileSync(join(old.dir, "assets/gen/car.png"), "CAR2");   // made again, same recipe (a new seed)
  assert.deepEqual(restorePictures(cache, old.dir, old.repo).restored, []);
  storePictures(cache, old.dir, old.repo);
  assert.equal(readFileSync(join(cache, "videos/v/gen/car.png"), "utf8"), "CAR2");
});

test("SHIPSHOW_PICTURES_CACHE moves the cache, and off turns it off", () => {
  const before = process.env.SHIPSHOW_PICTURES_CACHE;
  try {
    process.env.SHIPSHOW_PICTURES_CACHE = "/somewhere/shared";
    assert.equal(picturesCache(), "/somewhere/shared");
    process.env.SHIPSHOW_PICTURES_CACHE = "off";
    assert.equal(picturesCache(), null);
  } finally {
    if (before === undefined) delete process.env.SHIPSHOW_PICTURES_CACHE; else process.env.SHIPSHOW_PICTURES_CACHE = before;
  }
});

test("build brings a kept picture back instead of refusing a scene that draws it", () => {
  const cache = mkdtempSync(join(tmpdir(), "kx-pic-cache-"));
  const dir = join(mkdtempSync(join(tmpdir(), "kx-pic-build-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "timing.json"), JSON.stringify({
    total: 6, scenes: [{ id: "01-intro", start: 0, duration: 6, sentences: [{ text: "Here is the car.", start: 0.5, duration: 4 }] }],
  }));
  writeFileSync(join(dir, "scenes.html"), `<section data-scene="01-intro"><img src="assets/gen/car.png" alt=""></section>\n`);
  const prompt = join(dir, "..", "car.txt");   // outside any checkout: named by absolute path
  writeFileSync(prompt, "a car");
  put(join(dir, "assets/gen/car.png"), "CAR");
  put(join(dir, "assets/gen/car.png.key"), key([{ path: prompt, sha256: sha("a car") }]));
  const build = () => spawnSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir],
    { env: { ...process.env, SHIPSHOW_PICTURES_CACHE: cache }, encoding: "utf8" });

  assert.equal(build().status, 0);                                        // kept
  renameSync(join(dir, "assets/gen"), join(dir, "..", "gen-retired"));   // the worktree went
  const r = build();
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /restored 1 generated picture/);
  assert.equal(readFileSync(join(dir, "assets/gen/car.png"), "utf8"), "CAR");

  writeFileSync(prompt, "a red car");                                    // re-prompted: kept, but not brought back
  renameSync(join(dir, "assets/gen"), join(dir, "..", "gen-retired-2"));
  const r2 = build();
  assert.notEqual(r2.status, 0);
  assert.match(r2.stderr, /assets\/gen\/car\.png \(kept, but not restored: its input .*car\.txt has changed/);
});

test("a prompt kept in the shared local layer restores its picture in a worktree that lacks the prompt", () => {
  const cache = mkdtempSync(join(tmpdir(), "kx-pic-cache-"));
  const main = mkdtempSync(join(tmpdir(), "kx-pic-main-"));   // the checkout whose local/ holds the video and its prompt
  const layer = join(main, "local"), video = join(layer, "videos/v");
  put(join(video, "generated/car.txt"), "a toy buggy on a ramp");
  put(join(video, "assets/gen/car.png"), "CAR");
  put(join(video, "assets/gen/car.png.key"), key([{ repo_path: "local/videos/v/generated/car.txt", sha256: sha("a toy buggy on a ramp") }]));
  const before = process.env.SHIPSHOW_LOCAL;
  process.env.SHIPSHOW_LOCAL = layer;
  try {
    storePictures(cache, video, mkdtempSync(join(tmpdir(), "kx-pic-wt-")));   // made from a worktree: no prompt in it
    renameSync(join(video, "assets"), join(main, "assets-aside"));           // a fresh worktree builds with no assets
    const wt = mkdtempSync(join(tmpdir(), "kx-pic-wt-"));
    const { restored, stale } = restorePictures(cache, video, wt);
    assert.deepEqual(stale, []);
    assert.deepEqual(restored, ["gen/car.png"]);
    assert.equal(readFileSync(join(video, "assets/gen/car.png"), "utf8"), "CAR");
  } finally {
    if (before === undefined) delete process.env.SHIPSHOW_LOCAL; else process.env.SHIPSHOW_LOCAL = before;
  }
});
