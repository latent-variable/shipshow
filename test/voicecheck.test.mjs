// The take checks (bin/voicecheck.py, bin/hearback.py, and how bin/voice.mjs and bin/review.mjs use
// them). CI has no venv, no OmniVoice and no Whisper: the Python logic that needs only the standard
// library runs on any python3, the signal logic needs numpy and soundfile (skipped without them), and
// the plumbing runs against fake workers the way the omnivoice tests do. The real models are run by
// hand: docs/DESIGN.md, *Checking every take*.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { BASE_PACE, REPO, VENV_PY, readWav, writeWav } from "../bin/lib.mjs";
import { CHECK_VERSION, HEARBACK_MIN, hearbackAvailable, levelStamp, listenSection, voiceCheckSection } from "../bin/hearback.mjs";
process.env.SHIPSHOW_TAKES_CACHE = "off";   // the voice runs here use fake workers: never read or write the real take cache (D106)

const BIN = join(REPO, "bin");
const python = (py, code, args = []) => spawnSync(py, ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(BIN)})\n${code}`, ...args], { encoding: "utf8" });
// These run the voice workers with a pretend model: their turn (D122) is taken on a file of their own, never the machine's.
process.env.VOICE_LOCK_FILE = join(mkdtempSync(join(tmpdir(), "ss-voicecheck-")), "voice.lock");

const can = (py, mods) => !!py && spawnSync(py, ["-c", `import ${mods}`], { stdio: "ignore" }).status === 0;
const plain = ["python3", "python"].find((p) => can(p, "sys"));
const numeric = [VENV_PY, "python3"].find((p) => can(p, "numpy, soundfile"));

test("the version and threshold node reads are the ones the Python files define", () => {
  assert.ok(Number.isInteger(CHECK_VERSION) && CHECK_VERSION >= 1);
  assert.ok(HEARBACK_MIN > 0.5 && HEARBACK_MIN < 1);
  assert.equal(levelStamp("k"), `v${CHECK_VERSION}:${createHash("sha256").update("k").digest("hex").slice(0, 12)}`);
  assert.equal(hearbackAvailable("/nonexistent/python"), false);
});

test("hear-back compares letters: spaces, punctuation, marks and spelled numbers do not count, a dropped or wrong word does", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback as h
a = h.agreement
print(a("Open FindBusiness today.", "Open Find Business today"))
print(a("It took twenty nine point three seconds.", "It took 29.3 seconds."))
print(a("Meet at four fifty seven.", "Meet at 4:57."))
print(a("Ready [laughter] now.", "Ready now."))
words = "Kokoro is a small text to speech model that runs on a laptop."
print(a(words, words.replace(" small", "")))
print(a(words, words.replace("small", "banana")))
print(a(words, "something else entirely"))
print(h.MIN)
print(a("Go back to nineteen fifty two.", "Go back to 1952."))
print(a("Meet in 1905, not 2026.", "Meet in nineteen oh five, not twenty twenty six."))
print(a("About forty percent of them.", "About 40% of them."))
print(a("A 2.5% rise.", "A two point five percent rise."))
`);
  assert.equal(r.status, 0, r.stderr);
  const [name, num, clock, mark, dropped, wrong, other, min, year, years, pct, pctDecimal] = r.stdout.trim().split("\n").map(Number);
  for (const x of [name, num, clock, mark, year, years]) assert.equal(x, 1);   // a year is read as a year or as a quantity, whichever the take matches
  assert.equal(pct, 1, "Whisper's 40% is the script's forty percent (#61)");
  assert.equal(pctDecimal, 1, "and the other way round, with a decimal");
  assert.ok(dropped < min, `one dropped word in twelve is under the threshold (${dropped})`);
  assert.ok(wrong < min, `one wrong word in twelve is under the threshold (${wrong})`);
  assert.ok(other < 0.5);
});

test("voicecheck: the burst is cut, a voice running out of it is not clean, a shout is found, takes are levelled", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const r = python(numeric, `
import numpy as np, voicecheck as v
sr = 24000
t = np.arange(int(sr * 0.5)) / sr
tone = lambda amp, n=0.5: (amp * np.sin(2 * np.pi * 220 * np.arange(int(sr * n)) / sr)).astype(np.float32)
quiet = lambda n: np.zeros(int(sr * n), dtype=np.float32)
burst = (0.05 * np.random.RandomState(1).randn(int(sr * 0.025))).astype(np.float32)
# the model's opening: a burst, silence, the voice
after, ok = v.clean(np.concatenate([burst, quiet(0.2), tone(0.3)]), sr)
print(ok, len(after) / sr < 0.75, v.windows(after[: int(sr * 0.01)], sr, 0.01)[0][1] < v.SILENT)
# the voice runs straight out of the burst: nothing to cut at
_, ok2 = v.clean(np.concatenate([burst, tone(0.3)]), sr)
print(ok2)
# a calm read and one with a stressed stretch 12 dB over it
calm = tone(0.1, 4.0)
loud = calm.copy(); loud[int(sr * 2.0):int(sr * 2.4)] *= 4
print(v.shout(calm, sr) is None, v.shout(loud, sr) is not None)
# levelling: a quiet and a loud take end at one speech level, nothing over the ceiling
a, b = v.level(tone(0.02, 1.0), sr), v.level(tone(0.9, 1.0), sr)
print(round(abs(v.speech_level(a, sr) - v.speech_level(b, sr)), 1), max(abs(a).max(), abs(b).max()) <= v.PEAK_MAX + 1e-6)
`);
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(r.stdout.trim().split("\n"), ["True True True", "False", "True True", "0.0 True"]);
});

test("voicecheck level: one gain, never a knee: a take reaches the target, a take with a spike stays quieter and is not clipped", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const r = python(numeric, `
import numpy as np, voicecheck as v
sr = 24000
body = (0.03 * np.random.RandomState(2).randn(sr * 2)).astype(np.float32)     # speech-level noise, peaks well under the ceiling
spiky = body.copy(); spiky[1000:1010] = 0.6                                   # one plosive, 26 dB over the body
for take in (body, spiky):
    out = v.level(take, sr)
    k = np.abs(take) > 1e-4
    ratio = out[k] / take[k]
    print(round(v.speech_level(out, sr), 1), round(float(np.abs(out).max()), 3), bool(np.allclose(ratio, ratio[0], rtol=1e-4)))
print(v.TARGET_DB, round(v.PEAK_MAX, 3))
`);
  assert.equal(r.status, 0, r.stderr);
  const [a, b, tgt] = r.stdout.trim().split("\n");
  const [target, ceiling] = tgt.split(" ").map(Number);
  const [lvA, peakA, linA] = a.split(" "), [lvB, peakB, linB] = b.split(" ");
  assert.equal(+lvA, target, "a take that fits reaches the target level");
  assert.ok(+peakA < ceiling && linA === "True");
  assert.ok(+lvB < target - 0.5, "a take with a spike stays quieter than the target");
  assert.ok(Math.abs(+peakB - ceiling) < 0.002, `the spike sits at the ceiling (${peakB} vs ${ceiling})`);
  assert.equal(linB, "True", "every sample is the take's own times one gain: nothing is clipped or squashed");
});

test("voicecheck level: Kokoro takes are levelled in place, once, and their cache key is untouched", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  mkdirSync(join(dir, "assets", "voice"), { recursive: true });
  const local = mkdtempSync(join(tmpdir(), "kx-local-"));
  const cfg = JSON.parse(readFileSync(join(dir, "video.json"), "utf8"));
  const speed = Math.round(BASE_PACE * 1.25 * 1000) / 1000;
  // Seed every take the way Kokoro would have voiced it, so nothing is voiced again: the key is the
  // one from before levelling existed, and has to stay valid.
  const sentences = ["01-intro", "02-idea"].flatMap((id) =>
    readFileSync(join(dir, "script", `${id}.txt`), "utf8").trim().replace(/\s+/g, " ").split(/(?<=[.!?])\s+(?=\S)/).map((text, i) => ({ id, i, text })));
  const wavs = sentences.map(({ id, i, text }, n) => {
    const wav = join(dir, "assets", "voice", `${id}-${String(i + 1).padStart(2, "0")}.wav`);
    const samples = Int16Array.from({ length: 24000 }, (_, k) => Math.round(Math.sin(k / 9) * (n % 2 ? 2000 : 12000)));
    writeWav(wav, { rate: 24000, channels: 1, samples });
    const key = JSON.stringify({ say: text, voice: cfg.voice, speed });
    writeFileSync(wav.replace(/\.wav$/, ".key"), key);
    return { wav, key };
  });
  const level = (wav) => {
    const s = readWav(wav).samples;
    return 20 * Math.log10(Math.sqrt(s.reduce((a, x) => a + (x / 32768) ** 2, 0) / s.length));
  };
  const before = wavs.map((w) => level(w.wav));
  assert.ok(Math.max(...before) - Math.min(...before) > 10);
  const run = () => spawnSync(process.execPath, [join(BIN, "voice.mjs"), dir, "--no-hearback"], { encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, HYPERFRAMES_PYTHON: numeric === "python3" ? "python3" : numeric } });
  let r = run();
  assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.match(r.stdout, /every sentence already voiced/, "a levelled take is not voiced again");
  assert.match(r.stdout, /levelled 4 take/);
  const after = wavs.map((w) => level(w.wav));
  assert.ok(Math.max(...after) - Math.min(...after) < 1, `levels are even after: ${after}`);
  for (const w of wavs) {
    assert.equal(readFileSync(w.wav.replace(/\.wav$/, ".key"), "utf8"), w.key, "the key is unchanged");
    assert.equal(readFileSync(w.wav.replace(/\.wav$/, ".lvl"), "utf8"), levelStamp(w.key));
  }
  const stamped = statSync(wavs[0].wav).mtimeMs;
  r = run();
  assert.doesNotMatch(r.stdout, /levelled/, "once levelled, never again");
  assert.equal(statSync(wavs[0].wav).mtimeMs, stamped);
});

// A fake python that hears: `-c import faster_whisper` succeeds, bin/hearback.py scores each take
// from a table keyed by its text, and bin/omnivoice.py writes tones and records the job file.
const fakeHearer = (scores) => {
  const path = join(mkdtempSync(join(tmpdir(), "kx-py-")), "python");
  writeFileSync(path, `#!${process.execPath}
import { appendFileSync, readFileSync, writeFileSync } from "node:fs";
import { writeWav } from ${JSON.stringify(join(BIN, "lib.mjs"))};
const [, , first, second] = process.argv;
if (first === "-c") process.exit(second.includes("faster_whisper") ? 0 : 1);
const spec = JSON.parse(readFileSync(second, "utf8"));
appendFileSync(second + ".log", JSON.stringify({ script: first.split("/").pop(), spec }) + "\\n");
const scores = ${JSON.stringify(scores)};
const check = (j, faults = []) => writeFileSync(j.wav.replace(/\\.wav$/, ".check"), JSON.stringify({ key: j.key, text: j.text, score: scores.find(([w]) => j.text.includes(w))?.[1] ?? 1, heard: "heard: " + j.text, faults, spelledChecked: true }));
if (first.endsWith("omnivoice.py")) {
  for (const j of spec.jobs) { writeWav(j.wav, { rate: 24000, channels: 1, samples: new Int16Array(24000) }); if (spec.hearback) check(j, j.text.includes("second") ? ["a shout at 0.4s, 9.1 dB over its own speech"] : []); }
} else if (first.endsWith("hearback.py")) {
  for (const j of spec.items) check(j);
}
`, { mode: 0o755 });
  return path;
};
const sentenceWith = (dir, word) => readFileSync(join(dir, "script", "02-idea.txt"), "utf8").includes(word);

test("voice hears every take back when it can, flags those under the threshold, and records them for the packet", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  const local = mkdtempSync(join(tmpdir(), "kx-local-"));
  assert.ok(sentenceWith(dir, "second"), "the template's second scene says 'second'");
  const py = fakeHearer([["box", 0.5]]);
  const run = (...args) => spawnSync(process.execPath, [join(BIN, "voice.mjs"), dir, ...args], { encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, HYPERFRAMES_PYTHON: py } });
  const log = () => readFileSync(join(dir, "assets", "omnivoice-jobs.json.log"), "utf8").trim().split("\n").map((l) => JSON.parse(l));

  let r = run("--engine", "omnivoice");
  assert.equal(r.status, 0, r.stderr);
  const worker = log()[0].spec;
  assert.equal(worker.hearback, true, "the worker is told it may hear takes back");
  assert.equal(worker.min, HEARBACK_MIN);
  assert.equal(worker.jobs.length, 2, "with hear-back, the template's two scenes of two sentences are two runs (DESIGN D47)");
  assert.ok(worker.jobs.every((j) => j.key.includes(`"check":${CHECK_VERSION}`) && j.key.includes('"ref":"heard"')), "a take's key carries the rules and the reference transcript");
  const vc = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")).voiceCheck;
  assert.equal(vc.hearBack, true);
  assert.equal(vc.checked, worker.jobs.length);
  assert.deepEqual(vc.flagged.map((f) => [f.scene, f.score]), [["02-idea", 0.5]]);
  assert.match(vc.flagged[0].text, /box/);
  assert.equal(vc.faults.length, 1, "a fault the worker kept is carried too");
  assert.match(r.stdout, /LISTEN 02-idea sentence 1-2: 50% heard back/);

  const packet = voiceCheckSection(JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")).voiceCheck).join("\n");
  assert.match(packet, /## Voice checks/);
  assert.match(packet, /\| 02-idea \| 1-2 \| 50% \| .*box.* \| heard: .*box/);
  assert.match(packet, /fault kept after retakes/);

  r = run("--engine", "omnivoice");
  assert.match(r.stdout, /every sentence already voiced/);
  assert.equal(log().length, 1, "takes already heard are not sent to the worker or heard again");

  // --no-hearback is a different read of the reference (no transcript), so its takes are voiced again
  const quiet = run("--engine", "omnivoice", "--no-hearback");
  assert.match(quiet.stdout, /voiced 4\/4/);
  assert.equal(log().at(-1).spec.hearback, false);
  assert.match(quiet.stdout, /hear-back is off/);
});

test("without faster-whisper nothing is required: takes are voiced, and the packet says nobody heard them", () => {
  const dir = join(mkdtempSync(join(tmpdir(), "kx-test-")), "demo");
  cpSync(join(REPO, "template"), dir, { recursive: true });
  const local = mkdtempSync(join(tmpdir(), "kx-local-"));
  const py = join(mkdtempSync(join(tmpdir(), "kx-py-")), "python");
  writeFileSync(py, `#!${process.execPath}
import { appendFileSync, readFileSync } from "node:fs";
import { writeWav } from ${JSON.stringify(join(BIN, "lib.mjs"))};
if (process.argv[2] === "-c") process.exit(1);
const spec = JSON.parse(readFileSync(process.argv[3], "utf8"));
appendFileSync(process.argv[3] + ".log", JSON.stringify(spec) + "\\n");
for (const j of spec.jobs) writeWav(j.wav, { rate: 24000, channels: 1, samples: new Int16Array(24000) });
`, { mode: 0o755 });
  const r = spawnSync(process.execPath, [join(BIN, "voice.mjs"), dir, "--engine", "omnivoice"], { encoding: "utf8", env: { ...process.env, SHIPSHOW_LOCAL: local, HYPERFRAMES_PYTHON: py } });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /not heard back/);
  const spec = JSON.parse(readFileSync(join(dir, "assets", "omnivoice-jobs.json.log"), "utf8").trim());
  assert.equal(spec.hearback, false);
  assert.ok(spec.jobs.every((j) => j.key.includes('"ref":"none"')));
  const vc = JSON.parse(readFileSync(join(dir, "timing.json"), "utf8")).voiceCheck;
  assert.equal(vc.hearBack, false);
  assert.match(voiceCheckSection(vc).join("\n"), /Not heard back/);
  assert.match(voiceCheckSection(undefined).join("\n"), /None recorded/);
  assert.ok(existsSync(join(dir, "assets", "narration.wav")));
});

test("omnivoice reference: a hissy clip goes to the model as recorded, and its hiss is not read as a voice that starts at once", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "kx-ref-"));
  const r = python(numeric, `
import numpy as np, soundfile as sf, omnivoice as o, voicecheck as v
sr = 24000; rng = np.random.default_rng(1)
t = np.arange(int(sr * 4.0)) / sr
voice = (0.2 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 1.5 * t) > 0)).astype(np.float32)
hiss = lambda n: (rng.standard_normal(n) * 0.012).astype(np.float32)   # about -38 dBFS, the owner's room
sf.write(sys.argv[1] + "/hissy.wav", voice + hiss(len(t)), sr)
a = o.quiet(sys.argv[1] + "/hissy.wav", "hissy", sys.argv[1] + "/cache", 0.0, 4.0)
x, _ = sf.read(sys.argv[1] + "/hissy.wav", dtype="float32"); y, _ = sf.read(str(a), dtype="float32")
print(round(float(np.max(np.abs(x[: len(y)] - y))), 4))
# a take of a hissy clone: the decoder's burst, 0.2 s of the room's hiss, then the voice
burst = (rng.standard_normal(int(sr * 0.03)) * 0.3).astype(np.float32)
tone = (0.2 * np.sin(2 * np.pi * 180 * np.arange(int(sr * 1.0)) / sr)).astype(np.float32)
take = np.concatenate([burst, hiss(int(sr * 0.2)), tone + hiss(int(sr * 1.0))])
out, ok = v.clean(take, sr)
print(ok, len(take) - len(out) > int(sr * 0.03))
`, [dir]);
  assert.equal(r.status, 0, r.stderr);
  const [diff, verdict] = r.stdout.trim().split("\n");
  assert.equal(Number(diff), 0, "the reference is the recording, sample for sample (it was denoised, which made the voice hollow)");
  assert.equal(verdict, "True True", "the hiss after the burst counts as the silence to cut at, so the take is clean and its burst is cut");
});

test("drama: a stall of the clone's hiss inside a take counts as a gap, and a take's ordinary pauses do not", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  // Voice at about -20 dBFS, a 3 s stall of hiss at -40 dBFS (above SILENT, so read as voice before), then voice again.
  const r = python(numeric, `
import numpy as np, drama
sr = 24000; rng = np.random.default_rng(1)
def voice(s): t = np.arange(int(sr * s)) / sr; return (0.14 * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))).astype(np.float32)
hiss = lambda s: (rng.standard_normal(int(sr * s)) * 0.01).astype(np.float32)
stalled = np.concatenate([hiss(0.2), voice(1.5), hiss(3.0), voice(1.2), hiss(0.2)])
paused = np.concatenate([hiss(0.2), voice(1.5), hiss(0.5), voice(1.2), hiss(0.6), voice(1.0), hiss(0.2)])
for a in (stalled, paused):
    print(round(drama.longest_gap(a, sr, drama.voiced(a, sr)), 1))
lead = np.concatenate([hiss(2.0), voice(1.5), hiss(0.2)])
print(round(drama.voiced(lead, sr)[0] * 0.01, 1))
`);
  assert.equal(r.status, 0, r.stderr);
  const [stalled, paused, leadIn] = r.stdout.trim().split("\n").map(Number);
  assert.ok(leadIn >= 1.7, `2 s of hiss before the first word is not voice, so trim() cuts it: the voice starts at ${leadIn} s`);
  assert.ok(stalled > 2.0, `the 3 s stall of hiss reads as a gap over GAP_DROP: ${stalled} s`);
  assert.ok(paused < 1.0, `half-second pauses are not a stall: ${paused} s`);
});

test("a take that drawls inside a sentence is found; the same line said well, and a pause between sentences, are not", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback, json
bad = [{"words": [{"w": "hand.", "at": 30.65}]}, {"words": [{"w": "Like", "at": 32.97}, {"w": "animals.", "at": 35.95}]}]
good = [{"words": [{"w": "hand.", "at": 21.97}]}, {"words": [{"w": "Like", "at": 23.1}, {"w": "animals.", "at": 23.24}]}]
beat = [{"words": [{"w": "Wait.", "at": 1.0}]}, {"words": [{"w": "Fortran?", "at": 4.5}]}]
year = [{"words": [{"w": "2026,", "at": 1.0}, {"w": "English", "at": 2.9}]}]
print(json.dumps([hearback.drawled(bad), hearback.drawled(good), hearback.drawled(beat), hearback.drawled(year)]))
`);
  assert.equal(r.status, 0, r.stderr);
  const [bad, good, beat, year] = JSON.parse(r.stdout);
  assert.equal(bad, '3.0 s between "Like" and "animals."', "the take that drawled");
  assert.equal(good, null, "the retake");
  assert.equal(beat, null, "a pause between two sentences is a beat, never a drawl");
  assert.equal(year, null, "the longest gap measured in a good take (1.9 s, a year said out loud) passes");
});

test("hear-back finds a sentence that is missing altogether, which the letter score misses", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback, json
line = "So, have you ever read them? No. And does anyone today say you don't understand your code because of it? Also no."
print(json.dumps([
  hearback.vanished(line, "So have you ever read them? And does anyone today say you don't understand your code because of it? Also no."),
  hearback.vanished(line, "So have you ever read them? No. And does anyone today say you don't understand your code because of it? Also no."),
  hearback.vanished("Fair enough. Except by hand. Like animals.", "Fair enough, except by hand."),
  hearback.vanished("By the end of 2025, Karpathy had agents writing eighty percent of his code.", "By the end of 2025, Carpathi had agents writing 80% of his code."),
  hearback.vanished("They called it the Exponential Time Hypothesis. ETH.", "They called it the exponential time hypothesis, E.T.H."),
  hearback.vanished("They called it the Exponential Time Hypothesis. E T H.", "They called it the exponential time hypothesis, ETH."),
  hearback.vanished("I say it. A cat.", "I say it."),
  round(hearback.agreement(line, "So have you ever read them? And does anyone today say you don't understand your code because of it? Also no."), 3),
]))
`);
  assert.equal(r.status, 0, r.stderr);
  const [dropped, whole, punchline, misheard, lettersHeard, lettersWritten, letterDropped, score] = JSON.parse(r.stdout);
  assert.deepEqual(dropped, ["No."], "the dropped two-letter answer is found");
  assert.deepEqual(whole, [], "nothing missing in a whole take");
  assert.deepEqual(punchline, ["Like animals."]);
  assert.deepEqual(misheard, [], "a misspelt name and digits for words are not a missing sentence");
  assert.deepEqual(lettersHeard, [], "an initialism heard as letters, E.T.H., is the written ETH");
  assert.deepEqual(lettersWritten, [], "an initialism told as letters, E T H, is the heard ETH");
  assert.deepEqual(letterDropped, ["A cat."], "joining letters still finds a dropped sentence that starts with one");
  assert.ok(score > 0.97, `the letter score alone passes the dropped take: ${score}`);
});

test("drama: when every seed stalls, the take with the shortest stall is kept with its fault instead of stopping the video", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const r = python(numeric, `
import sys, types, numpy as np
sys.modules["mlx"] = types.ModuleType("mlx"); core = types.ModuleType("mlx.core"); core.random = types.SimpleNamespace(seed=lambda s: None); core.set_cache_limit = lambda n: None; core.clear_cache = lambda: None; core.get_active_memory = lambda: 0; core.get_peak_memory = lambda: 0
sys.modules["mlx.core"] = core; sys.modules["mlx"].core = core
import drama
sr = 24000; rng = np.random.default_rng(2)
def voice(s): t = np.arange(int(sr * s)) / sr; return (0.14 * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))).astype(np.float32)
hiss = lambda s: (rng.standard_normal(int(sr * s)) * 0.01).astype(np.float32)
class Model:
    def __init__(self, stalls): self.stalls = list(stalls)
    def generate(self, text, **_):
        s = self.stalls.pop(0)
        a = np.concatenate([voice(1.2), hiss(s), voice(1.0)]) if s else np.concatenate([voice(1.2), hiss(0.4), voice(1.0)])
        return [types.SimpleNamespace(audio=a, sample_rate=sr)]
job = {"seed": 1, "text": "x"}
a, _, fault, _ = drama.one_take(Model([3.0, 2.4, 2.8]), job, 0, {})
print(fault, round(len(a) / sr, 1))
a, _, fault, _ = drama.one_take(Model([3.0, 0, 2.8]), job, 0, {})
print(fault, round(len(a) / sr, 1))
`);
  assert.equal(r.status, 0, r.stderr);
  const [stalled, clean] = r.stdout.trim().split("\n");
  assert.match(stalled, /^stalled for 2\.\d s mid-line 4\.\d$/, `the 2.4 s stall is the one kept, with its fault: ${stalled}`);
  assert.match(clean, /^None 2\.\d$/, `a clean seed is taken as soon as it comes: ${clean}`);
});

test("drama: a take keeps the soft end of its last word, and still loses the hiss after it", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const r = python(numeric, `
import numpy as np, drama
sr = 24000; rng = np.random.default_rng(3)
def voice(s, db): t = np.arange(int(sr * s)) / sr; return 10 ** (db / 20) * np.sin(2 * np.pi * 120 * t)
room = lambda s, db: rng.standard_normal(int(sr * s)) * 10 ** (db / 20)
def kept(a): return round(((drama.voiced(a, sr)[1] + 1) * int(sr * .01)) / sr, 2)
# "quickly": the voice, the shut mouth of a stop consonant, a soft last syllable, then the room
print(kept(np.concatenate([voice(1.5, -14), room(.07, -75), voice(.15, -36), room(1.5, -75)])))
# a clone's hiss close under the voice is not a soft ending
print(kept(np.concatenate([voice(1.5, -14), room(2.0, -36)])))
`);
  assert.equal(r.status, 0, r.stderr);
  const [soft, hiss] = r.stdout.trim().split("\n").map(Number);
  assert.ok(soft >= 1.71 && soft <= 1.75, `the last syllable ends at 1.72 s; kept to ${soft}`);
  assert.ok(hiss <= 1.8, `the voice ends at 1.5 s; of the 2 s of hiss after it only EDGE_BACK (0.25 s) may stay; kept to ${hiss}`);
});

test("drama: each line hears the video's first take and the take before it, as one long generate() call would (D83)", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "heard-"));
  mkdirSync(join(dir, "model"));
  writeFileSync(join(dir, "model", "config.json"), "{}");
  const r = spawnSync(numeric, ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(BIN)})
import json, types, numpy as np
sys.modules["mlx"] = types.ModuleType("mlx"); core = types.ModuleType("mlx.core"); core.random = types.SimpleNamespace(seed=lambda s: None); core.set_cache_limit = lambda n: None; core.clear_cache = lambda: None; core.get_active_memory = lambda: 0; core.get_peak_memory = lambda: 0
core.stack = lambda xs, axis=0: np.stack(xs, axis=axis); core.array = np.asarray
sys.modules["mlx.core"] = core; sys.modules["mlx"].core = core
d3 = types.ModuleType("d3"); d3.DEFAULT_TEMPERATURE, d3.DEFAULT_TOP_K, d3.DEFAULT_TOP_P, d3.DEFAULT_MAX_FRAMES = 0.7, 30, 0.7, 1024
chunking = types.ModuleType("chunking"); chunking.split_text = lambda t: t.split("|")
pkg = types.ModuleType("mlx_audio.tts.models.fish_drama3"); pkg.drama3 = d3; pkg.chunking = chunking
for m in ("mlx_audio", "mlx_audio.tts", "mlx_audio.tts.models"): sys.modules[m] = types.ModuleType(m)
sys.modules["mlx_audio.tts.models.fish_drama3"] = pkg; sys.modules["mlx_audio.tts.models.fish_drama3.drama3"] = d3
sys.modules["mlx_audio.tts.models.fish_drama3.chunking"] = chunking
heard = []
class Model:
    sample_rate = 24000
    codec = types.SimpleNamespace(reset_streaming_state=lambda: None)
    def _voice(self, audio, text): return types.SimpleNamespace(references=[("ref", None)])
    def build_frames(self, refs, history, chunk):
        heard.append([chunk, [t for t, _ in history]]); return chunk, None
    def _frames(self, frames, rows, voice, n, *sampling): return [np.full(10, len(frames), dtype=np.int32)] * 3
    def _result(self, codes, i, t, stream, final):
        t = np.arange(12000) / 24000
        return types.SimpleNamespace(audio=(0.14 * np.sin(2 * np.pi * 180 * t)).astype(np.float32))
utils = types.ModuleType("mlx_audio.tts.utils"); utils.load_model = lambda p: Model(); sys.modules["mlx_audio.tts.utils"] = utils
import soundfile as sf, drama
d = sys.argv[1]
sf.write(d + "/ref.wav", np.zeros(48000, dtype=np.float32), 24000)
def video(name, lines, only=None):
    wavs = [f"{d}/{name}-{i}.wav" for i in range(len(lines))]
    jobs = [{"text": t, "plain": t, "written": t, "wav": w, "key": "k", "seed": 1, "after": wavs[i - 1] if i else None, "anchor": wavs[0] if i else None}
            for i, (t, w) in enumerate(zip(lines, wavs))]
    json.dump({"speed": 1.0, "voice": {"name": "x", "wav": d + "/ref.wav", "text": "hello"}, "model": {"path": d + "/model"}, "hearback": False,
               "jobs": [jobs[i] for i in (only if only is not None else range(len(jobs)))]}, open(d + "/spec.json", "w"))
    heard.clear(); drama.main(d + "/spec.json"); return list(heard)
print(json.dumps(video("long", ["a1|a2", "b1", "c1|c2"])))
print(json.dumps(video("short", ["a1", "b1", "c1"])))
print(json.dumps(video("long", ["a1|a2", "B1", "c1|c2"], only=[1])))
`, dir], { encoding: "utf8", env: { ...process.env, SHIPSHOW_DRAMA_FORCE: "1" } });
  assert.equal(r.status, 0, r.stderr);
  const [long, short, edited] = r.stdout.trim().split("\n").filter((l) => l.startsWith("[")).map((l) => JSON.parse(l));
  assert.deepEqual(long, [["a1", []], ["a2", ["a1"]], ["b1", ["a1", "a2"]], ["c1", ["a1", "b1"]], ["c2", ["a1", "c1"]]],
    "every chunk hears the video's first chunk and the chunk just before it, across lines as within one");
  assert.deepEqual(short, [["a1", []], ["b1", ["a1"]], ["c1", ["a1", "b1"]]], "a one-chunk first take is heard once, as the pinned chunk");
  assert.deepEqual(edited, [["B1", ["a1", "a2"]]], "a line voiced again on its own hears the takes kept beside it, read from their turns files");
  assert.ok(existsSync(join(dir, "long-0.turns.npz")), "a kept take saves its turns beside it");
});

test("hear-back finds words a take says that its line does not: a take it heard, said again (D83)", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback as h, json
cases = [
  ("And speaking as a model that finishes sentences for a living: stop me in the middle of a curl command, and I'll write you a web address too.",
   "On October 26th, the AI company Cohere published this in speaking as a model that finishes sentences for a living. Stop me in the middle of a curl command and I'll write you a web address too."),
  ("That looks less like a guess, and more like a memory.", "That looks less like a guess and more like a memory. Quen 3.8 flash next, 170 times out of a thousand,"),
  ("Nvidia's Nemotron, a hundred and seventy one times out of a thousand. Cohere's own coding model, ten.", "Invidia's NemoTron, 171 times out of 1,000. Cohere's own coding model, 10."),
  ("Not the file list. Not the network settings. This: probe payload, A B C one two three.", "Not the file list, not the network settings. This, probe payload, ABC123."),
  ("I said a thing. A cat.", "I said a thing."),
]
print(json.dumps([h.added(*c) for c in cases]))
`);
  assert.equal(r.status, 0, r.stderr);
  const [opening, previous, numbers, letters, dropped] = JSON.parse(r.stdout);
  assert.equal(opening.length, 1, "the video's first line said again at the start of another");
  assert.match(opening[0], /october twenty sixth/);
  assert.equal(previous.length, 1, "the line before said again at the end");
  assert.deepEqual(numbers, [], "digits for words are not extra words");
  assert.deepEqual(letters, [], "letters run together are not extra words");
  assert.deepEqual(dropped, [], "a dropped sentence adds nothing");
});

test("drama: a take that says part of a take it heard is voiced again without hearing them, and the clean one is kept (D83)", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "repeat-"));
  mkdirSync(join(dir, "model"));
  writeFileSync(join(dir, "model", "config.json"), "{}");
  const r = spawnSync(numeric, ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(BIN)})
import json, types, numpy as np
sys.modules["mlx"] = types.ModuleType("mlx"); core = types.ModuleType("mlx.core"); core.random = types.SimpleNamespace(seed=lambda s: None); core.set_cache_limit = lambda n: None; core.clear_cache = lambda: None; core.get_active_memory = lambda: 0; core.get_peak_memory = lambda: 0
core.stack = lambda xs, axis=0: np.stack(xs, axis=axis); core.array = np.asarray
sys.modules["mlx.core"] = core; sys.modules["mlx"].core = core
d3 = types.ModuleType("d3"); d3.DEFAULT_TEMPERATURE, d3.DEFAULT_TOP_K, d3.DEFAULT_TOP_P, d3.DEFAULT_MAX_FRAMES = 0.7, 30, 0.7, 1024
chunking = types.ModuleType("chunking"); chunking.split_text = lambda t: [t]
pkg = types.ModuleType("mlx_audio.tts.models.fish_drama3"); pkg.drama3 = d3; pkg.chunking = chunking
for m in ("mlx_audio", "mlx_audio.tts", "mlx_audio.tts.models"): sys.modules[m] = types.ModuleType(m)
sys.modules["mlx_audio.tts.models.fish_drama3"] = pkg; sys.modules["mlx_audio.tts.models.fish_drama3.drama3"] = d3
sys.modules["mlx_audio.tts.models.fish_drama3.chunking"] = chunking
calls = []
class Model:
    sample_rate = 24000
    codec = types.SimpleNamespace(reset_streaming_state=lambda: None)
    def _voice(self, audio, text): return types.SimpleNamespace(references=[])
    def build_frames(self, refs, history, chunk):
        calls.append([chunk, [t for t, _ in history]]); return chunk, None
    def _frames(self, frames, rows, voice, n, *sampling): return [np.zeros(10, dtype=np.int32)] * 3
    def _result(self, codes, i, t, stream, final):
        t = np.arange(24000) / 24000
        return types.SimpleNamespace(audio=(0.14 * np.sin(2 * np.pi * 180 * t)).astype(np.float32))
utils = types.ModuleType("mlx_audio.tts.utils"); utils.load_model = lambda p: Model(); sys.modules["mlx_audio.tts.utils"] = utils
import soundfile as sf, drama, hearback
hearback.available = lambda: True
hearback.samples_from = lambda a, sr: a
said = {"first line here": "first line here", "second line here": "second line here"}
def hear_words(_):
    chunk, history = calls[-1]
    text = said[chunk] + (" and the first line here said again" if history else "")
    return text, [{"w": w, "start": i * 0.05, "end": i * 0.05 + 0.04} for i, w in enumerate(text.split())]
hearback.hear_words = hear_words
d = sys.argv[1]
sf.write(d + "/ref.wav", np.zeros(48000, dtype=np.float32), 24000)
wavs = [d + "/a.wav", d + "/b.wav"]
parts = lambda t: [[{"w": w, "say": w} for w in t.split()]]
jobs = [{"text": t, "plain": t, "written": t, "wav": w, "key": "k", "seed": 1, "parts": parts(t), "after": wavs[i - 1] if i else None, "anchor": wavs[0] if i else None}
        for i, (t, w) in enumerate(zip(["first line here", "second line here"], wavs))]
json.dump({"speed": 1.0, "voice": {"name": "x", "wav": d + "/ref.wav", "text": "hello"}, "model": {"path": d + "/model"}, "hearback": True, "min": 0.9, "jobs": jobs}, open(d + "/spec.json", "w"))
drama.main(d + "/spec.json")
print(json.dumps([calls, json.load(open(d + "/b.check"))["heard"], json.load(open(d + "/b.check"))["faults"]]))
`, dir], { encoding: "utf8", env: { ...process.env, SHIPSHOW_DRAMA_FORCE: "1" } });
  assert.equal(r.status, 0, r.stderr);
  const [calls, heard, faults] = JSON.parse(r.stdout.trim().split("\n").filter((l) => l.startsWith("[")).at(-1));
  assert.deepEqual(calls, [["first line here", []], ["second line here", ["first line here"]], ["second line here", []]],
    "the second line hears the first, repeats it, and is voiced again without hearing it");
  assert.equal(heard, "second line here", "the clean take is the one kept");
  assert.deepEqual(faults, []);
  assert.match(r.stderr, /voicing it again without hearing them/);
});

test("drama: a kept take that opens by repeating another line is cut at its own first word, and left whole when that is not clear (D124)", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "head-"));
  mkdirSync(join(dir, "model"));
  writeFileSync(join(dir, "model", "config.json"), "{}");
  // Every word is a tone of its own pitch and the pretend Whisper reads the pitches back out of the audio, so what is
  // "heard" after a cut is what the file really holds.
  const r = spawnSync(numeric, ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(BIN)})
import json, types, numpy as np, soundfile as sf
sys.modules["mlx"] = types.ModuleType("mlx"); core = types.ModuleType("mlx.core"); core.random = types.SimpleNamespace(seed=lambda s: None); core.set_cache_limit = lambda n: None; core.clear_cache = lambda: None; core.get_active_memory = lambda: 0; core.get_peak_memory = lambda: 0
sys.modules["mlx.core"] = core; sys.modules["mlx"].core = core
SR = 24000
BEFORE = "and studies of people judging work are not encouraging"
LINE = "In a recent trial, two engineers built the same tool. Nobody noticed."
BODY = "In a recent trial two engineers built the same tool . Nobody noticed"
UNLIKE = "the scores dropped for all of them"   # shares no letter with "In", so only the check on the first word can refuse the cut
VOCAB = sorted(set((BEFORE + " " + UNLIKE + " " + BODY + " EN").replace(".", "").split()))
def tone(word):
    t = np.arange(int(0.2 * SR)) / SR
    return 0.14 * np.sin(2 * np.pi * (300 + 60 * VOCAB.index(word)) * t)
def say(text):   # "." is a pause of 0.4 s, "~" one of 2.3 s; words are 0.05 s apart
    out = []
    for w in text.split():
        if w in ".~": out.append(np.zeros(int({".": 0.4, "~": 2.3}[w] * SR)))
        else: out += [tone(w), np.zeros(int(0.05 * SR))]
    return np.concatenate(out).astype(np.float32)
now = {}
class Model:
    def generate(self, text, **_): return [types.SimpleNamespace(audio=say(now["says"]), sample_rate=SR)]
utils = types.ModuleType("mlx_audio.tts.utils"); utils.load_model = lambda p: Model()
for m in ("mlx_audio", "mlx_audio.tts"): sys.modules[m] = types.ModuleType(m)
sys.modules["mlx_audio.tts.utils"] = utils
import drama, hearback
hearback.available = lambda: True
hearback.samples_from = lambda a, sr: a
def hear_words(a):
    win, words = 240, []
    for k in range(len(a) // win):
        seg = a[k * win:(k + 1) * win]
        if np.sqrt((seg ** 2).mean()) < 0.01: continue
        w = VOCAB[int(np.clip(round((np.argmax(np.abs(np.fft.rfft(seg * np.hanning(win), 2400))) * 10 - 300) / 60), 0, len(VOCAB) - 1))]
        if words and words[-1]["w"] == w and k * 0.01 - words[-1]["end"] < 0.02: words[-1]["end"] = (k + 1) * 0.01
        else: words.append({"w": w, "start": k * 0.01, "end": (k + 1) * 0.01})
    words = [w for w in words if w["end"] - w["start"] > 0.05]
    return " ".join(w["w"] for w in words), words if now["timed"] else []
hearback.hear_words = hear_words
d = sys.argv[1]
sf.write(d + "/ref.wav", np.zeros(48000, dtype=np.float32), SR)
parts = [[{"w": w, "say": w} for w in s.split()] for s in ("In a recent trial, two engineers built the same tool.", "Nobody noticed.")]
def run(name, says, timed=True, floor=0.9):
    now.update(says=says, timed=timed)
    job = {"text": LINE, "plain": LINE, "written": LINE, "wav": f"{d}/{name}.wav", "key": "k", "seed": 1, "parts": parts}
    json.dump({"speed": 1.0, "voice": {"name": "x", "wav": d + "/ref.wav", "text": "hello"}, "model": {"path": d + "/model"}, "hearback": True, "min": floor, "jobs": [job]}, open(d + "/spec.json", "w"))
    drama.main(d + "/spec.json")
    c = json.load(open(f"{d}/{name}.check"))
    a, _ = sf.read(f"{d}/{name}.wav", dtype="float32")
    now["timed"] = True
    text, words = hear_words(a)
    print(json.dumps({"name": name, "file": text, "times": [w["start"] for w in words], "heard": c["heard"], "score": c["score"], "faults": c["faults"], "rounds": c["rounds"],
                      "at": [w["at"] for s in c["timing"]["sentences"] for w in s["words"]]}))
run("clean", BODY)
run("head", BEFORE + " . " + BODY)
run("stallInHead", "and studies of people ~ judging work are not encouraging . " + BODY)
run("stallInLine", BEFORE + " . " + BODY.replace("trial", "trial ~"))
run("spelled", BEFORE + " . " + BODY + " EN")
run("tail", BODY + " . " + BEFORE)
run("bothEnds", BEFORE + " . " + BODY + " . " + BEFORE, floor=0.3)   # a low floor, so the score is not what refuses the cut
run("noPause", BEFORE + " " + BODY)
run("firstWordGone", UNLIKE + " . " + BODY.replace("In ", ""))
run("sentenceGone", BEFORE + " . " + BODY.replace(" . Nobody noticed", ""), floor=0.3)
run("wordsGone", BEFORE + " . " + BODY.replace("engineers built the same ", ""))
run("untimed", BEFORE + " . " + BODY, timed=False)
`, dir], { encoding: "utf8", env: { ...process.env, SHIPSHOW_DRAMA_FORCE: "1" } });
  assert.equal(r.status, 0, r.stderr);
  const got = Object.fromEntries(r.stdout.trim().split("\n").filter((l) => l.startsWith("{")).map((l) => JSON.parse(l)).map((x) => [x.name, x]));
  const before = "and studies of people judging work are not encouraging", line = got.clean.file;
  assert.equal(line, "In a recent trial two engineers built the same tool Nobody noticed");
  assert.equal(got.clean.rounds, 1, "a clean take is kept at once");

  const near = (x) => x.at.forEach((t, i) => assert.ok(Math.abs(t - x.times[i]) < 0.03, `${x.name}: word ${i} is timed ${t} and sounds at ${x.times[i]}`));
  assert.equal(got.head.rounds, 5, "every round repeated the line before, so the cut is what fixed it");
  assert.equal(got.head.file, line, "the file says the line once");
  assert.equal(got.head.heard, line, "the .check holds what is in the file");
  assert.equal(got.head.score, 1);
  assert.deepEqual(got.head.faults, [], "the repeat is gone, so its fault is too");
  assert.ok(got.head.times[0] > 0.05 && got.head.times[0] < 0.2, `a little quiet is kept before the first word: ${got.head.times[0]}`);
  near(got.head);

  assert.equal(got.stallInHead.file, line);
  assert.deepEqual(got.stallInHead.faults, [], "a stall in what was cut off is not in the file");
  assert.equal(got.stallInLine.file, line);
  assert.match(got.stallInLine.faults.join(), /^stalled for 2\.\d s mid-line$/, "a stall in the line itself is still listed");
  assert.equal(got.spelled.file, `${line} EN`);
  assert.deepEqual(got.spelled.faults, ['spelled out: heard the letters "EN"'], "another fault of the take is still listed");

  for (const [name, says] of Object.entries({
    tail: `${line} ${before}`, bothEnds: `${before} ${line} ${before}`, noPause: `${before} ${line}`, firstWordGone: `the scores dropped for all of them ${line.replace("In ", "")}`,
    sentenceGone: `${before} ${line.replace(" Nobody noticed", "")}`, wordsGone: `${before} ${line.replace("engineers built the same ", "")}`, untimed: `${before} ${line}`,
  })) {
    assert.equal(got[name].file, says, `${name}: the take is left whole`);
    assert.equal(got[name].heard, says, name);
    assert.match(got[name].faults.join(), /said more than its line/, `${name}: and still listed to listen to`);
  }
});

test("hear-back reads numbers as the script says them, and a name Whisper writes in capitals is not spelled out (2026-10-29)", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback as h, json
print(json.dumps([
  round(h.agreement("Nvidia's Nemotron, a hundred and seventy one times out of a thousand.", "Invidia's NemoTron, 171 times out of 1,000."), 3),
  round(h.agreement("This: probe payload, A B C one two three.", "This, probe payload, ABC-123."), 3),
  round(h.agreement("three hundred and seventy times", "370 times"), 3),
  round(h.agreement("It began in nineteen fifty two.", "It began in 1952."), 3),
  h.vanished("Cohere's own coding model, ten. Qwen, three.", "Cohere's own coding model, 10. Quen, 3."),
  h.spelled_out("Qwen 3.8 Flash Next ran it.", "Kwen three point eight Flash Next ran it.", "QUEN 3.8 flash next ran it."),
  h.spelled_out("With n switches, two to the n.", "With en switches, two to the en.", "With EN switches, two to the EN."),
  h.spelled_out("It ran fine.", "It ran fine.", "It ran WXYZ fine."),
  h.spelled_out("Start the node server.", "Start the node server.", "Start the NODE server."),
]))
`);
  assert.equal(r.status, 0, r.stderr);
  const [hundredAnd, digitwise, threeHundred, year, gone, quen, en, stray, node] = JSON.parse(r.stdout);
  assert.ok(hundredAnd >= 0.97, `"a hundred and seventy one" is "171": ${hundredAnd}`);
  assert.ok(digitwise >= 0.97, `"A B C one two three" is "ABC-123": ${digitwise}`);
  assert.ok(threeHundred >= 0.97, `"three hundred and seventy" is "370": ${threeHundred}`);
  assert.ok(year >= 0.97, `years still read as years: ${year}`);
  assert.deepEqual(gone, [], "digits for words are not a missing sentence");
  assert.deepEqual(quen, [], "a name heard in capitals, close to a word of the line, is that word");
  assert.deepEqual(en, ["EN"], "a short letter respelling is still caught");
  assert.deepEqual(stray, ["WXYZ"], "a capital word like nothing in the line still counts");
  assert.deepEqual(node, ["NODE"], "an ordinary word spelled out letter by letter comes back as itself and still counts");
});

test("hear-back finds letters spelled out that the script never spells: the respelling \"en\" said \"E N\"", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback as h, json
cases = [
  ("With n switches, there are two to the n settings.", "With en switches, there are two to the en settings.", "With EN switches, there are two to the EN settings."),
  ("the square root of n, for example", "the square root of en, for example", "the square root of E N, for example"),
  ("It grows like n over log n.", "It grows like en over log en.", "It grows like E.N. over log E-N."),
  ("c to the n is just two to the n", "c to the n is just two to the n", "C to the N is just two to the N"),
  ("In 2001 they made ETH, and OpenAI said NP.", "In 2001 they made E T H, and Open A I said N P.", "In 2001 they made ETH, and OpenAI said NP. AI. E.T.H."),
  ("I said a thing. A cat.", "I said a thing. A cat.", "I said a thing. A cat. I A."),
]
print(json.dumps([h.spelled_out(*c) for c in cases]))
`);
  assert.equal(r.status, 0, r.stderr);
  const [plainN, spaced, dotted, letterN, acronyms, words] = JSON.parse(r.stdout);
  assert.deepEqual(plainN, ["EN"], "Whisper's \"EN\" for the variable n, once however often it comes");
  assert.deepEqual(spaced, ["EN"], "Parakeet's \"E N\" joins into one group");
  assert.deepEqual(dotted, ["EN"], "\"E.N.\" and \"E-N\" are the same letters");
  assert.deepEqual(letterN, [], "a single letter said as itself is not spelled out");
  assert.deepEqual(acronyms, [], "acronyms the script writes, or tells the voice to spell, are fine");
  assert.deepEqual(words, [], "a capital A or I alone is a word");
});

test("drama: a take that spells out letters is voiced again, and kept with the fault only when every round does", { skip: !numeric && "no python with numpy and soundfile" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "spelled-"));
  mkdirSync(join(dir, "model"));
  writeFileSync(join(dir, "model", "config.json"), "{}");
  const r = spawnSync(numeric, ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(BIN)})
import json, types, numpy as np, soundfile as sf
sys.modules["mlx"] = types.ModuleType("mlx"); core = types.ModuleType("mlx.core"); core.random = types.SimpleNamespace(seed=lambda s: None); core.set_cache_limit = lambda n: None; core.clear_cache = lambda: None; core.get_active_memory = lambda: 0; core.get_peak_memory = lambda: 0
sys.modules["mlx.core"] = core; sys.modules["mlx"].core = core
heard = {"lines": []}
class Model:
    def generate(self, text, **_):
        t = np.arange(24000) / 24000
        return [types.SimpleNamespace(audio=(0.14 * np.sin(2 * np.pi * 180 * t)).astype(np.float32), sample_rate=24000)]
utils = types.ModuleType("mlx_audio.tts.utils"); utils.load_model = lambda p: Model()
for m in ("mlx_audio", "mlx_audio.tts"): sys.modules[m] = types.ModuleType(m)
sys.modules["mlx_audio.tts.utils"] = utils
import drama, hearback
hearback.available = lambda: True
hearback.samples_from = lambda a, sr: a
def hear_words(_):
    said = heard["lines"].pop(0)
    return said, [{"w": w, "start": i * 0.2, "end": i * 0.2 + 0.15} for i, w in enumerate(said.split())]
hearback.hear_words = hear_words
d = sys.argv[1]
sf.write(d + "/ref.wav", np.zeros(48000, dtype=np.float32), 24000)
def run(lines, name):
    heard["lines"] = list(lines)
    job = {"text": "two to the en", "plain": "two to the en", "written": "two to the n", "wav": f"{d}/{name}.wav", "key": "k", "seed": 1,
           "parts": [[{"w": "two", "say": "two"}, {"w": "to", "say": "to"}, {"w": "the", "say": "the"}, {"w": "n", "say": "en"}]]}
    json.dump({"speed": 1.0, "voice": {"name": "x", "wav": d + "/ref.wav", "text": "hello"}, "model": {"path": d + "/model"}, "hearback": True, "min": 0.5, "jobs": [job]}, open(d + "/spec.json", "w"))
    drama.main(d + "/spec.json")
    c = json.load(open(f"{d}/{name}.check"))
    print(json.dumps([len(lines) - len(heard["lines"]), c["heard"], c["faults"]]))
run(["two to the EN", "two to the E N", "two to the N", "two to the EN", "two to the EN"], "fixed")
run(["two to the EN"] * 5, "kept")
`, dir], { encoding: "utf8", env: { ...process.env, SHIPSHOW_DRAMA_FORCE: "1" } });
  assert.equal(r.status, 0, r.stderr);
  const [fixed, kept] = r.stdout.trim().split("\n").filter((l) => l.startsWith("[")).map((l) => JSON.parse(l));
  assert.deepEqual(fixed, [3, "two to the N", []], "voiced again until the letter is said as a letter, then kept clean");
  assert.equal(kept[0], 5, "every round tried");
  assert.deepEqual(kept[2], ['spelled out: heard the letters "EN"'], "kept with the fault, so the voice step lists it to listen to");
});

test("the second listen: the packet says what Parakeet flagged, and says so when it heard an older narration", { skip: !plain && "no python3" }, () => {
  const listen = { model: "mlx-community/parakeet-tdt-0.6b-v3@ed2b7e8c", narration: "abc", min: 0.9, scenes: [
    { scene: "02-puzzle", score: 0.95, heard: "two to the E N settings", missing: [], spelled: ["EN"], flag: true },
    { scene: "03-doubling", score: 0.99, heard: "fine", missing: [], spelled: [], flag: false }] };
  const now = listenSection(listen, true).join("\n");
  assert.match(now, /\| 02-puzzle \| 95% \|  \| EN \| two to the E N settings \|/);
  assert.doesNotMatch(now, /03-doubling/, "only flagged scenes are listed");
  assert.match(listenSection(listen, false).join("\n"), /Stale/);
  assert.match(listenSection(null, false).join("\n"), /npm run setup:listen/);
  const r = python(plain, `
import listen
print(listen.said("two to the n, and ETH; n-th", {"n": "en", "ETH": "E T H"}))
`);
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout.trim(), "two to the en, and E T H; en-th", "the same whole-word swap as bin/lib.mjs spoken()");
});

test("the second listen: a scene is heard in windows cut at its pauses, so a short sentence after a pause is not lost to the model", { skip: !plain && "no python3" }, () => {
  // doom-weights 15-close, as timing.json laid it (2026-11-09, issue #129): Parakeet heard this scene whole and skipped "Thanks for watching."
  const r = python(plain, `
import json, listen
S = [(772.06, 1.0), (774.48, 3.52), (779.38, 5.16), (785.02, 1.36), (787.58, 1.24), (790.32, 4.04), (795.44, 5.22),
     (812.75, 4.92), (818.85, 0.56), (820.21, 3.42), (824.13, 6.44), (831.55, 4.62), (837.17, 1.02)]
sents = [{"start": a, "duration": d} for a, d in S]
w = listen.windows(sents)
print(json.dumps([[round(a, 3), round(b, 3), idx] for a, b, idx in w]))
print(json.dumps([[round(a, 3), round(b, 3), idx] for a, b, idx in listen.windows(sents, limit=1000, pause=1000)]))
print(json.dumps(listen.windows([{"start": 0.0, "duration": 2.0}, {"start": 2.1, "duration": 2.0}, {"start": 30.0, "duration": 20.0}, {"start": 50.2, "duration": 1.0}])))
`);
  assert.equal(r.status, 0, r.stderr);
  const [win, whole, tight] = r.stdout.trim().split("\n").map((l) => JSON.parse(l));
  assert.deepEqual(win.flatMap((x) => x[2]), [...Array(13).keys()], "every sentence is in one window, in order");
  assert.deepEqual(win.at(-1)[2], [12], "the last sentence, a second after a pause, is heard by itself");
  assert.deepEqual(win.find((x) => x[2].includes(2))[2], [2, 3], "two sentences under half a second apart (0.48 s) stay in one clip");
  assert.ok(win.length > 8, "the rest follow pauses and are each heard alone");
  assert.deepEqual(whole.map((x) => x[2].length), [13], "with no limit and no pause rule it is the one clip that lost the sentence");
  assert.ok(win.at(-1)[1] <= 838.19 + 0.3 + 1e-6 && win.at(-1)[0] >= 837.17 - 0.2 - 1e-6, "a clip takes at most 0.2 s before its first word and 0.3 s after its last");
  // a 20 s sentence stands alone, whatever the limit; two sentences 0.1 s apart stay together
  assert.deepEqual(tight.map((x) => x[2]), [[0, 1], [2], [3]]);
  assert.equal(tight[0][1], 4.1 + 0.3, "the tail is 0.3 s when the silence after it allows");
  const near = python(plain, `
import json, listen
print(json.dumps(listen.windows([{"start": 0.0, "duration": 2.0}, {"start": 2.2, "duration": 1.0}], pause=0.1)))
`);
  assert.equal(near.status, 0, near.stderr);
  const [[, aEnd], [bStart]] = JSON.parse(near.stdout);
  assert.ok(aEnd <= bStart + 1e-9 && aEnd <= 2.1 + 1e-9, "a clip never reaches into the sentence beside it: lead and tail are held to half the gap");
});

test("hear-back: a take checked before spelled_out existed is read again from what was heard, its timing kept", { skip: !plain && "no python3" }, () => {
  const dir = mkdtempSync(join(tmpdir(), "oldcheck-"));
  const wav = join(dir, "s-r01.wav");
  writeFileSync(wav, "");
  writeFileSync(join(dir, "s-r01.check"), JSON.stringify({ key: "k", text: "two to the en", score: 0.99, heard: "two to the EN", faults: [], timing: { matched: 4, words: 4 } }));
  const r = python(plain, `
import hearback, json
hearback.score = lambda *a: (_ for _ in ()).throw(SystemExit("heard again"))
hearback.check([{"text": "two to the en", "written": "two to the n", "wav": ${JSON.stringify(wav)}, "key": "k"}])
print(open(${JSON.stringify(join(dir, "s-r01.check"))}).read())
`);
  assert.equal(r.status, 0, r.stderr);
  const c = JSON.parse(r.stdout);
  assert.deepEqual(c.faults, ['spelled out: heard the letters "EN"']);
  assert.equal(c.spelledChecked, true);
  assert.deepEqual(c.timing, { matched: 4, words: 4 }, "the run's word times are kept");
});

test("Drama 3 ranks a take that repeated another line under every take without a repeat (D105)", { skip: !plain && "no python3" }, () => {
  const r = python(plain, `
import hearback as h
# take_rank(ok, gone, spelled, extra, clean, got): the largest is kept
repeat = h.take_rank(False, [], [], ["here is a question that"], False, 0.91)   # said the video's first sentence first
dropped = h.take_rank(False, ["punchline"], [], [], True, 0.95)                 # dropped a sentence, nothing added
spelled = h.take_rank(False, [], ["en"], [], True, 0.97)
clean = h.take_rank(True, [], [], [], True, 0.99)
print(max([repeat, dropped, spelled, clean]) == clean)
print(max([repeat, dropped]) == dropped)          # the bug: a repeat used to outrank a dropped sentence
print(max([repeat, spelled]) == spelled)
print(max([repeat, h.take_rank(False, ["a", "b", "c"], [], [], False, 0.5)])[0])   # worst non-repeat still wins: key starts True
print(h.take_rank(True, [], [], [], True, 0.99) > h.take_rank(True, [], [], [], True, 0.98))
`);
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(r.stdout.trim().split("\n"), ["True", "True", "True", "True", "True"]);
});
