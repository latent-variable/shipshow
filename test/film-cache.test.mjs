import assert from "node:assert/strict";
import { chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";

test("film build and join create cache from a clean checkout", () => {
  const film = join(REPO, "videos/if-p-equals-np/film");
  const dir = mkdtempSync(join(tmpdir(), "ss-film-cache-"));
  mkdirSync(join(dir, "kit"));
  cpSync(join(film, "build.py"), join(dir, "build.py"));
  cpSync(join(film, "build.sh"), join(dir, "build.sh"));
  writeFileSync(join(dir, "kit", "__init__.py"), "");
  writeFileSync(join(dir, "kit", "cross.py"), "KEYS = ()\ndef cross(*args): pass\n");
  writeFileSync(join(dir, "kit", "cut.py"), [
    "FPS = 30",
    "class Cut:",
    "    def __init__(self):",
    "        self.d = {'film': {'size': [2, 2], 'end': 1}}",
    "        self.shots = [{'id': 'fixture', 'f0': 0, 'f1': 1}]",
    "",
  ].join("\n"));

  const build = spawnSync("sh", [join(dir, "build.sh"), "cut.toml", "final", "no-such-shot"], { encoding: "utf8" });
  assert.equal(build.status, 0, build.stderr);
  assert.ok(existsSync(join(dir, "cache", "opening.lock")), "build creates its lock under cache/");

  const joinDir = join(mkdtempSync(join(tmpdir(), "ss-film-join-")), "film");
  mkdirSync(join(joinDir, "out"), { recursive: true });
  mkdirSync(join(joinDir, "tools"));
  cpSync(join(film, "join.sh"), join(joinDir, "join.sh"));
  const ffmpeg = join(joinDir, "tools", "ffmpeg");
  writeFileSync(ffmpeg, "#!/bin/sh\nfor target do :; done\n: > \"$target\"\n");
  chmodSync(ffmpeg, 0o755);
  writeFileSync(join(joinDir, "srt_join.py"), "");
  const joined = spawnSync("sh", [join(joinDir, "join.sh"), "merged", "section"], {
    encoding: "utf8",
    env: { ...process.env, PATH: `${join(joinDir, "tools")}:${process.env.PATH}` },
  });
  assert.equal(joined.status, 0, joined.stderr);
  assert.ok(existsSync(join(joinDir, "out", "merged.mp4")), "join writes its intermediate under cache/");
});
