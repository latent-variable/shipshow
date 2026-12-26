// One voice model at a time on a machine (bin/voiceturn.py, D122).
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { REPO, run } from "../bin/lib.mjs";

const code = `import sys, time; sys.path.insert(0, ${JSON.stringify(join(REPO, "bin"))}); sys.dont_write_bytecode = True
import voiceturn; [voiceturn.take(sys.argv[2], say_every=float(sys.argv[3]), give_up=float(sys.argv[4]), poll=0.02) for _ in "12"]   # twice: a process never waits for itself
print("in", flush=True); time.sleep(float(sys.argv[1])); print("out", flush=True)`;
const newLock = () => join(mkdtempSync(join(tmpdir(), "ss-voiceturn-")), "cache", "voice.lock");
const start = (lock, seconds, tool = "test", say = 60, giveUp = 60) => {
  const p = spawn("python3", ["-c", code, seconds, tool, say, giveUp].map(String), { env: { ...process.env, VOICE_LOCK_FILE: lock } });
  p.out = p.err = "";
  p.stdout.on("data", (d) => (p.out += d));
  p.stderr.on("data", (d) => (p.err += d));
  p.ended = new Promise((ok) => p.on("close", ok));
  return p;
};
const until = async (ok) => { while (!ok()) await new Promise((r) => setTimeout(r, 10)); };

test("a second voice job waits, says at once and again who holds the turn, and gets it when the holder is killed", { timeout: 30000 }, async () => {
  const lock = newLock(), first = start(lock, 60, "first job");
  await until(() => first.out.includes("in"));
  const written = JSON.parse(readFileSync(lock, "utf8"));
  assert.deepEqual([written.pid, written.tool], [first.pid, "first job"]);
  assert.ok(!Number.isNaN(Date.parse(written.since)) && written.cwd);
  const second = start(lock, 0, "second job", 0.1);
  await until(() => second.err.split("\n").length > 2);
  assert.match(second.err, new RegExp(`^voice turn: waiting .*pid ${first.pid} \\(first job\\) in .*, since \\d{4}-`));
  assert.equal(second.out, "");
  first.kill("SIGKILL");
  assert.equal(await second.ended, 0);
  assert.equal(second.out, "in\nout\n");
  assert.equal(JSON.parse(readFileSync(lock, "utf8")).tool, "second job");
});

test("a job that waits too long stops, naming the holder, and leaves the file as it was", { timeout: 30000 }, async () => {
  const lock = newLock(), first = start(lock, 60, "first job");
  await until(() => first.out.includes("in"));
  const before = readFileSync(lock, "utf8"), second = start(lock, 0, "second job", 60, 0.1);
  assert.notEqual(await second.ended, 0);
  assert.match(second.err, new RegExp(`gave up after .*pid ${first.pid} `));
  assert.equal(readFileSync(lock, "utf8"), before);
  first.kill();
  await first.ended;
});

test("a line nobody can read, left by some other tool, still lets the next job in", { timeout: 30000 }, async () => {
  const lock = newLock();
  await start(lock, 0).ended;
  writeFileSync(lock, "not json\n");
  assert.equal(await start(lock, 0, "next").ended, 0);
  assert.equal(JSON.parse(readFileSync(lock, "utf8")).tool, "next");
});

test("both engines take the turn before they load a model, and Drama 3 checks memory after it has it", () => {
  const text = (file) => readFileSync(join(REPO, "bin", file), "utf8");
  for (const file of ["drama.py", "omnivoice.py"]) {
    const turn = text(file).indexOf("voiceturn.take(");
    assert.ok(turn > 0 && turn < text(file).indexOf("model = load_model("), file);
  }
  assert.ok(text("drama.py").indexOf("voiceturn.take(") < text("drama.py").indexOf("free = available_gb()"));
});

test("run tells each whole line a worker says on stderr as it is said", async () => {
  const told = [];
  await run(process.execPath, ["-e", 'process.stderr.write("voice tu"); setTimeout(() => process.stderr.write("rn: a\\nb\\n"), 50)'], { tell: (l) => told.push(l) });
  assert.deepEqual(told, ["voice turn: a", "b"]);
});
