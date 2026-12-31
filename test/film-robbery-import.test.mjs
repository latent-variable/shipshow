import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";

// The robbery shots all draw with shots/robink.py. Without it, build.py cannot
// draw a robbery shot on a cold cache, so the section fails to build.
test("the robbery shot modules import their shared ink module", () => {
  const film = join(REPO, "videos/if-p-equals-np/film");
  const code = [
    "import importlib, sys",
    "sys.path.insert(0, '.')",
    "for m in ('shots.robink', 'shots.robclip', 'shots.robdraw', 'shots.robflat'):",
    "    importlib.import_module(m)",
    "print('ok')",
  ].join("\n");
  const run = spawnSync("python3", ["-I", "-c", code], { cwd: film, encoding: "utf8" });
  assert.equal(run.status, 0, run.stderr);
  assert.equal(run.stdout.trim(), "ok");
});
