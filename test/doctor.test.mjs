// The Drama 3 memory line in bin/doctor.mjs honours SHIPSHOW_DRAMA_FORCE, the escape hatch bin/drama.py
// honours. Runs doctor with a fake vm_stat reporting under 40 GB free and a fake Drama 3 python that
// imports fine, so only the memory line decides. Drama 3 is Apple Silicon only: skipped elsewhere.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";

const armMac = process.platform === "darwin" && process.arch === "arm64";

// 1,000 pages of 16 KB = 16 MB free: well under the 40 GB the gate asks for.
const lowMemory = "Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free: 600.\nPages inactive: 400.\n";

function doctorDrama(force) {
  const dir = mkdtempSync(join(tmpdir(), "doctor-test-"));
  writeFileSync(join(dir, "vm_stat"), `#!/bin/sh\ncat <<'EOF'\n${lowMemory}EOF\n`);
  chmodSync(join(dir, "vm_stat"), 0o755);
  const fakePy = join(dir, "python");
  writeFileSync(fakePy, "#!/bin/sh\nexit 0\n");   // imports succeed; a drama.py run writes no wav and is reported as a miss
  chmodSync(fakePy, 0o755);
  const env = { ...process.env, PATH: `${dir}:${process.env.PATH}`, SHIPSHOW_DRAMA_PYTHON: fakePy };
  delete env.SHIPSHOW_DRAMA_FORCE;
  if (force) env.SHIPSHOW_DRAMA_FORCE = "1";
  return spawnSync(process.execPath, [join(REPO, "bin", "doctor.mjs"), "--drama"], { encoding: "utf8", env });
}

const memoryLine = (out) => out.stdout.split("\n").find((l) => l.includes("Memory for Drama 3")) || "";

test("doctor --drama fails the memory line below 40 GB without the escape hatch", { skip: !armMac && "Apple Silicon only" }, () => {
  const out = doctorDrama(false);
  assert.match(memoryLine(out), /^MISS\s+Memory for Drama 3: about 40 GB free \(have 0\)/);
  assert.equal(out.status, 1);
});

test("doctor --drama accepts the memory line under SHIPSHOW_DRAMA_FORCE=1, the override drama.py honours", { skip: !armMac && "Apple Silicon only" }, () => {
  const out = doctorDrama(true);
  assert.match(memoryLine(out), /^ok\s+Memory for Drama 3: about 40 GB free \(have 0\), forced by SHIPSHOW_DRAMA_FORCE=1/);
  assert.doesNotMatch(out.stdout, /Memory for Drama 3[^\n]*\n\s+fix:/);
});
