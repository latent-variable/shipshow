import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, renameSync, utimesSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { REPO, pageProblem, renderSettings, themeCss } from "../bin/lib.mjs";
import { shotKey, shotSpec } from "../bin/shot.mjs";

// A finished video whose last build wrote index.html at t=1000 s, with its render made after that. Each input is then
// dated by hand, so the test does not depend on how fast the checkout wrote the files. package.mjs is run as a script,
// the way a person runs it, against a fake render in SHIPSHOW_OUT (no HyperFrames, no network).
function video(times, theme = readdirSync(join(REPO, "themes"))[0], builtWith = theme) {
  const root = mkdtempSync(join(tmpdir(), "shipshow-stale-"));
  const dir = join(root, "stale-video");
  mkdirSync(join(dir, "script"), { recursive: true });
  const out = join(root, "out");
  mkdirSync(out);
  const local = join(root, "local");
  mkdirSync(local);
  const files = {
    "video.json": JSON.stringify({ title: "Stale", theme, youtube: { title: "A stale page", description: "Built, then edited." } }),
    "scenes.html": "<section data-scene=\"01-intro\"></section>",
    "timing.json": JSON.stringify({ total: 5, scenes: [{ id: "01-intro", start: 0, duration: 5, sentences: [] }] }),
    "script/01-intro.txt": "Hello.",
    "index.html": "<html></html>",
    "meta.json": JSON.stringify({ id: "stale-video", name: "Stale", theme: builtWith, renderSettings: { video: { title: "Stale", theme }, local: {}, files: [] } }),
  };
  for (const [f, body] of Object.entries(files)) writeFileSync(join(dir, f), body);
  const previous = process.env.SHIPSHOW_LOCAL;
  process.env.SHIPSHOW_LOCAL = local;
  try {
    themeCss(JSON.parse(readFileSync(join(dir, "video.json"), "utf8")).theme, dir);
    const meta = JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
    meta.renderSettings = renderSettings(dir);
    writeFileSync(join(dir, "meta.json"), JSON.stringify(meta));
  } finally {
    if (previous === undefined) delete process.env.SHIPSHOW_LOCAL;
    else process.env.SHIPSHOW_LOCAL = previous;
  }
  writeFileSync(join(out, "stale-video.mp4"), "mp4");
  const dated = { ...Object.fromEntries(Object.keys(files).map((f) => [f, 900])), "index.html": 1000, ...times };
  for (const [f, t] of Object.entries(dated)) utimesSync(join(dir, f), t, t);
  utimesSync(join(out, "stale-video.mp4"), 2000, 2000);
  return { dir, out };
}

function pack(dir, out, local = join(out, "..", "local")) {
  // SHIPSHOW_LOCAL points at an empty layer, so this machine's own local/config.json cannot stand in for the case under test
  return spawnSync(process.execPath, [join(REPO, "bin", "package.mjs"), dir], { cwd: REPO, encoding: "utf8", env: { ...process.env, SHIPSHOW_OUT: out, SHIPSHOW_LOCAL: local } });
}

test("package refuses a render of a page built before a scene was edited, even with the timing unchanged (#259)", () => {
  // the failed build refused a new ding: index.html is the last good page, the scene was edited after it
  const { dir, out } = video({ "script/01-intro.txt": 1100 });
  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /not packaged: script\/01-intro\.txt changed after index\.html was built/);
});

test("edited local media stales render and package, and local screenshot bytes change the cache key (#285)", () => {
  const { dir, out } = video({});
  const screenshot = join(dir, "page.html"), footage = join(dir, "footage.mp4"), clip = join(dir, "clip.gif");
  cpSync(join(REPO, "test", "fixtures", "clips", "band.gif"), clip);
  writeFileSync(screenshot, "<html>before</html>");
  const encoded = spawnSync("ffmpeg", ["-v", "error", "-f", "lavfi", "-i", "color=red:size=64x48:rate=30:duration=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", footage], { encoding: "utf8" });
  assert.equal(encoded.status, 0, encoded.stderr);
  writeFileSync(join(dir, "scenes.html"), '<section data-scene="01-intro"><figure data-shot="page.html"></figure><figure data-footage="footage.mp4"></figure><figure class="ss-meme" data-clip="clip.gif"></figure></section>');

  const cache = mkdtempSync(join(tmpdir(), "shipshow-local-shot-cache-"));
  const spec = shotSpec('data-shot="page.html"', dir);
  const keyBefore = shotKey(spec);
  const entry = join(cache, keyBefore);
  mkdirSync(entry);
  cpSync(join(REPO, "test", "fixtures", "memegen", "templates", "tiny", "default.png"), join(entry, "shot.png"));
  writeFileSync(join(entry, "meta.json"), JSON.stringify({ url: spec.url, select: spec.select, find: spec.find, title: "Local page", capturedAt: "2026-12-26", mark: null, light: true }));

  const built = spawnSync(process.execPath, [join(REPO, "bin", "build.mjs"), dir], { cwd: REPO, encoding: "utf8", env: { ...process.env, SHIPSHOW_SHOTS_CACHE: cache } });
  assert.equal(built.status, 0, built.stdout + built.stderr);
  const meta = JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
  assert.deepEqual(meta.mediaSources.map(({ path }) => path).sort(), [screenshot, footage, clip].sort(), "build records every local source");

  const before = [screenshot, footage].map((f) => [f, readFileSync(f)]);
  writeFileSync(screenshot, "<html>edited after build</html>");
  writeFileSync(footage, "footage edited after build");
  for (const file of [screenshot, footage]) utimesSync(file, 900, 900);
  const keyAfter = shotKey(shotSpec('data-shot="page.html"', dir));
  assert.notEqual(keyAfter, keyBefore, "a local screenshot edit must take a fresh capture on rebuild");

  const local = join(out, "..", "local");
  const previous = process.env.SHIPSHOW_LOCAL;
  process.env.SHIPSHOW_LOCAL = local;
  try {
    assert.match(pageProblem(dir), /footage, clip or local screenshot sources changed after index\.html was built/);
    assert.match(pageProblem(dir, { settings: false }), /footage, clip or local screenshot sources changed after index\.html was built/);
    for (const [file, bytes] of before) writeFileSync(file, bytes);
    for (const file of [screenshot, footage]) utimesSync(file, 900, 900);
    writeFileSync(clip, "clip edited after build");
    utimesSync(clip, 900, 900);
    assert.match(pageProblem(dir), /footage, clip or local screenshot sources changed after index\.html was built/, "a clip alone is noticed");
  } finally {
    if (previous === undefined) delete process.env.SHIPSHOW_LOCAL;
    else process.env.SHIPSHOW_LOCAL = previous;
  }
  const r = pack(dir, out, local);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /footage, clip or local screenshot sources changed after index\.html was built/);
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

test("package refuses a render when a new script was never voiced (#270)", () => {
  const { dir, out } = video({});
  const added = join(dir, "script", "02-new.txt");
  writeFileSync(added, "Written, never voiced.\n");
  utimesSync(added, 900, 900);
  const now = Date.now() / 1000;
  utimesSync(join(dir, "index.html"), now + 10, now + 10);
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20);

  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /script\/02-new\.txt is not in timing\.json/);
});

test("package refuses a render when the theme's CSS changed after the page was built (#259)", () => {
  // the theme is in the repo and must not be touched: the page is dated older than the theme, which stands for an edited theme
  const { dir, out } = video({ "index.html": 1000, "video.json": 900 });
  const r = pack(dir, out);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /themes\/.*\/theme\.css changed after index\.html was built/);
});

test("package refuses a render when a copied theme asset changed after the page was built (#275)", () => {
  const now = Date.now() / 1000;
  const name = "stale-asset-test";
  const { dir, out } = video({ "index.html": now + 10, "video.json": 900 });
  const local = join(out, "..", "local");
  const theme = join(local, "themes", name);
  const font = join(theme, "fonts", "demo.woff2");
  mkdirSync(join(theme, "fonts"), { recursive: true });
  writeFileSync(join(theme, "theme.css"), '@font-face { src: url("fonts/demo.woff2"); }');
  writeFileSync(font, "font before build");
  const config = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  config.theme = name;
  writeFileSync(join(dir, "video.json"), JSON.stringify(config));

  const previous = process.env.SHIPSHOW_LOCAL;
  process.env.SHIPSHOW_LOCAL = local;
  try {
    themeCss(name, dir);
    const meta = JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
    meta.theme = name;
    meta.renderSettings = renderSettings(dir);
    writeFileSync(join(dir, "meta.json"), JSON.stringify(meta));
  } finally {
    if (previous === undefined) delete process.env.SHIPSHOW_LOCAL;
    else process.env.SHIPSHOW_LOCAL = previous;
  }

  // Keep timestamps older than the built page so the content snapshot, not an mtime, proves freshness.
  const copiedFont = join(dir, "assets", "theme", "fonts", "demo.woff2");
  for (const path of [join(theme, "theme.css"), font, copiedFont, join(dir, "video.json")]) utimesSync(path, 900, 900);
  writeFileSync(font, "changed font with an old timestamp");
  utimesSync(font, 900, 900);
  utimesSync(join(dir, "index.html"), now + 10, now + 10);
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20);

  const r = pack(dir, out, local);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /theme assets changed after index\.html was built/);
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
  const config = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  config.youtube.title = "An updated title";
  writeFileSync(join(dir, "video.json"), JSON.stringify(config));
  utimesSync(join(dir, "video.json"), now + 30, now + 30);
  const r = pack(dir, out);
  assert.doesNotMatch(r.stderr, /out of date|render again/, "the title is read by package itself, so the page is not stale");
  // it got past the freshness checks to the next thing this bare fixture lacks
  assert.match(r.stderr, /no thumbnail\.html/);
});

test("package refuses when render-affecting video settings changed after the render", () => {
  const now = Date.now() / 1000;
  for (const setting of [{ flair: { ambient: "stars" } }, { loudness: -16 }]) {
    const { dir, out } = video({ "index.html": now + 10, "video.json": now + 5 });
    utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20);
    const config = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
    Object.assign(config, setting);
    writeFileSync(join(dir, "video.json"), JSON.stringify(config));
    utimesSync(join(dir, "video.json"), now + 30, now + 30);

    const r = pack(dir, out);
    assert.equal(r.status, 1, r.stdout + r.stderr);
    assert.match(r.stderr, /render-affecting inputs changed after index\.html was built/);
  }
});

test("package refuses changed local config and missing render snapshots", () => {
  const now = Date.now() / 1000;
  const localCase = video({ "index.html": now + 10, "video.json": now + 5 });
  utimesSync(join(localCase.out, "stale-video.mp4"), now + 20, now + 20);
  const local = join(localCase.out, "local");
  mkdirSync(local);
  writeFileSync(join(local, "config.json"), JSON.stringify({ speed: 1.1 }));
  const localResult = pack(localCase.dir, localCase.out, local);
  assert.equal(localResult.status, 1, localResult.stdout + localResult.stderr);
  assert.match(localResult.stderr, /render-affecting inputs changed after index\.html was built/);

  const oldCase = video({ "index.html": now + 10, "video.json": now + 5 });
  utimesSync(join(oldCase.out, "stale-video.mp4"), now + 20, now + 20);
  writeFileSync(join(oldCase.dir, "meta.json"), JSON.stringify({ theme: readdirSync(join(REPO, "themes"))[0] }));
  const oldResult = pack(oldCase.dir, oldCase.out);
  assert.equal(oldResult.status, 1, oldResult.stdout + oldResult.stderr);
  assert.match(oldResult.stderr, /render settings were not recorded/);
});

test("package refuses when a configured local sound kit changed after render", () => {
  const now = Date.now() / 1000;
  const { dir, out } = video({ "index.html": now + 10, "video.json": now + 5 });
  utimesSync(join(out, "stale-video.mp4"), now + 20, now + 20);
  const local = join(out, "local");
  mkdirSync(join(local, "sfx"), { recursive: true });
  const config = { sfx: { kit: "custom" } };
  writeFileSync(join(local, "config.json"), JSON.stringify(config));
  const kitFile = join(local, "sfx", "custom.json");
  writeFileSync(kitFile, JSON.stringify({ tonic: "C", sounds: { ding: { voice: "ding" } } }));

  const hash = (path) => existsSync(path) ? createHash("sha256").update(readFileSync(path)).digest("hex") : null;
  const meta = JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
  meta.renderSettings = {
    video: { title: "Stale", theme: readdirSync(join(REPO, "themes"))[0] },
    local: config,
    themeAssets: meta.renderSettings.themeAssets,
    files: [join(REPO, "kit", "sfx.json"), kitFile].sort().map((path) => ({ path, hash: hash(path) })),
  };
  writeFileSync(join(dir, "meta.json"), JSON.stringify(meta));

  writeFileSync(kitFile, JSON.stringify({ tonic: "D", sounds: { ding: { voice: "ding" } } }));
  const r = pack(dir, out, local);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /render-affecting inputs changed after index\.html was built/);
});

test("package refuses to repackage into a folder holding a thumbnail this version no longer makes (#300)", () => {
  // the video dropped thumbnail-b.html since its last package; the old PNG must not sit beside the current set
  const { dir, out } = video({});
  // dated after the page, so the theme (dated now) is older than it and the page reads as current
  utimesSync(join(dir, "index.html"), 4e9, 4e9);
  utimesSync(join(out, "stale-video.mp4"), 5e9, 5e9);
  writeFileSync(join(dir, "thumbnail.html"), "<html></html>");
  const to = join(out, "publish", "stale-video");
  mkdirSync(to, { recursive: true });
  writeFileSync(join(to, "stale-video-thumbnail-b.png"), "png");
  const r = spawnSync(process.execPath, [join(REPO, "bin", "package.mjs"), dir, "--to", to], { cwd: REPO, encoding: "utf8", env: { ...process.env, SHIPSHOW_OUT: out, SHIPSHOW_LOCAL: join(out, "..", "local") } });
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stderr, /holds thumbnails this version no longer makes \(stale-video-thumbnail-b\.png\)/);
  assert.ok(existsSync(join(to, "stale-video-thumbnail-b.png")), "the old file is named, never deleted");
});
