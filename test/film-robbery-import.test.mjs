import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { REPO } from "../bin/lib.mjs";

// shots/robink.py was left out of the first commit, so no robbery shot could be drawn.
// Read, not run: the film's own code needs OpenCV, which the tests do without.
test("every kit and shot module the film imports is in the repo", () => {
  const film = join(REPO, "videos/if-p-equals-np/film");
  const isModule = (...at) => existsSync(`${join(film, ...at)}.py`) || existsSync(join(film, ...at));
  const missing = [];
  let read = 0;
  for (const file of readdirSync(film, { recursive: true }).filter((f) => f.endsWith(".py"))) {
    const code = readFileSync(join(film, file), "utf8");
    for (const [, from] of code.matchAll(/^\s*(?:from|import) ((?:kit|shots)(?:\.\w+)+)/gm)) {
      read += 1;
      if (!isModule(...from.split("."))) missing.push(`${file}: ${from}`);
    }
    for (const [, folder, name] of code.matchAll(/^\s*from (kit|shots) import (.+)$/gm)) {
      for (const one of name.replace(/[#;].*/, "").split(",").map((n) => n.trim().split(" ")[0]).filter(Boolean)) {
        read += 1;
        if (!isModule(folder, one)) missing.push(`${file}: ${folder}.${one}`);
      }
    }
  }
  assert.ok(read > 100, `only ${read} imports read, so this proves little`);
  assert.deepEqual(missing, []);
});
