import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { test } from "node:test";
import { DRAMA, REPO, writeWav } from "../bin/lib.mjs";
import { CHECK_VERSION } from "../bin/hearback.mjs";

const freshVideo = () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-drama-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  writeFileSync(join(dir, "script", "01-intro.txt"), "One line.\nAnother line.\n");
  writeFileSync(join(dir, "script", "02-idea.txt"), "A third line.\nA fourth line.\n");
  return dir;
};

const testVoice = () => {
  const local = mkdtempSync(join(tmpdir(), "kx-drama-local-"));
  mkdirSync(join(local, "voices"));
  writeFileSync(join(local, "voices", "mine.wav"), "not really audio");
  writeFileSync(join(local, "voices", "mine.txt"), " The words in the clip. \n");
  return local;
};

const fakeDrama = (withHearback = false) => {
  const worker = join(mkdtempSync(join(tmpdir(), "kx-drama-worker-")), "python");
  writeFileSync(worker, `#!${process.execPath}
import { appendFileSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { writeWav } from ${JSON.stringify(join(REPO, "bin", "lib.mjs"))};
if (process.argv[2] === "-c") process.exit(${withHearback} && process.argv[3].includes("faster_whisper") ? 0 : 1);
const spec = JSON.parse(readFileSync(process.argv[3], "utf8"));
if (!process.argv[2].endsWith("/drama.py")) process.exit(0);
appendFileSync(join(dirname(process.argv[3]), "calls.log"), JSON.stringify({ hearback: spec.hearback, jobs: spec.jobs.length }) + "\\n");
for (const j of spec.jobs) {
  appendFileSync(join(dirname(process.argv[3]), "seen.log"), j.text + "\\n");
  writeWav(j.wav, { rate: 24000, channels: 1, samples: new Int16Array(24000) });
  if (j.keyFile) writeFileSync(j.keyFile, j.key);
}
`, { mode: 0o755 });
  return worker;
};

const checkout = (dir) => {
  const copy = join(mkdtempSync(join(tmpdir(), "kx-drama-checkout-")), "demo");
  cpSync(dir, copy, { recursive: true, filter: (src) => !["assets", "timing.json", "index.html"].includes(src.slice(dir.length + 1)) });
  return copy;
};

test("a Drama model override gets a distinct cache key while the default key stays unchanged", () => {
  const a = freshVideo(), local = testVoice(), py = fakeDrama(), cache = mkdtempSync(join(tmpdir(), "kx-drama-cache-"));
  const run = (dir, model) => {
    const env = { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, HYPERFRAMES_PYTHON: "/nonexistent", SHIPSHOW_TAKES_CACHE: cache };
    delete env.SHIPSHOW_DRAMA_MODEL;
    if (model) env.SHIPSHOW_DRAMA_MODEL = model;
    return spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama", "--voice", "mine"], { encoding: "utf8", env });
  };

  assert.equal(run(a).status, 0);
  const defaultKey = readFileSync(join(a, "assets", "voice", "01-intro-r01.key"), "utf8");
  const voice = `mine@${createHash("sha256").update(readFileSync(join(local, "voices", "mine.wav"))).update("The words in the clip.").digest("hex").slice(0, 16)}`;
  assert.equal(defaultKey, JSON.stringify({ engine: "drama", text: "One line.", say: "One line.", voice, speed: 1.25, model: DRAMA.revision, take: "line+stretch", rules: 7, check: CHECK_VERSION, ref: "given", hearback: false }), "the default key carries the take-ranking rules' version (rules: 7) and its hear-back mode");

  const b = checkout(a);
  const custom = run(b, "/models/custom-drama");
  assert.equal(custom.status, 0, custom.stderr);
  assert.equal(readFileSync(join(b, "assets", "seen.log"), "utf8").trim().split("\n").length, 4, "the override cannot restore takes generated with the default model");
  const customKey = readFileSync(join(b, "assets", "voice", "01-intro-r01.key"), "utf8");
  assert.notEqual(customKey, defaultKey, "the selected model override is part of the key");
});

test("Drama re-voices cached no-hear-back takes when hear-back is enabled", () => {
  const dir = freshVideo(), local = testVoice(), py = fakeDrama(true), cache = mkdtempSync(join(tmpdir(), "kx-drama-cache-"));
  const run = (...args) => spawnSync(process.execPath, [join(REPO, "bin", "voice.mjs"), dir, "--engine", "drama", "--voice", "mine", ...args], {
    encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, SHIPSHOW_DRAMA_PYTHON: py, HYPERFRAMES_PYTHON: "/nonexistent", SHIPSHOW_TAKES_CACHE: cache },
  });

  const quiet = run("--no-hearback");
  assert.equal(quiet.status, 0, quiet.stderr);
  const firstKey = readFileSync(join(dir, "assets", "voice", "01-intro-r01.key"), "utf8");
  const heard = run();
  assert.equal(heard.status, 0, heard.stderr);
  const secondKey = readFileSync(join(dir, "assets", "voice", "01-intro-r01.key"), "utf8");
  const calls = readFileSync(join(dir, "assets", "calls.log"), "utf8").trim().split("\n").map((line) => JSON.parse(line));
  assert.equal(JSON.parse(firstKey).hearback, false, "a take made without hear-back says so");
  const { hearback, ...asBefore } = JSON.parse(firstKey);
  assert.equal(secondKey, JSON.stringify(asBefore), "a heard take keeps the key it always had, so approved takes are not voiced again");
  assert.deepEqual(calls.map((call) => call.hearback), [false, true], "enabling hear-back runs Drama again so its retries and word times are produced");
});
