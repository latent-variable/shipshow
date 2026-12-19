// The shared picture cache (DESIGN D112). A video's generated pictures live in its gitignored assets/, which a retired
// worktree takes with it, but their recipes are committed (a prompt file, a seed in the video's notes). The picture tools
// (~/.agents/bin/gpubox and localimg) write <picture>.key beside each picture: the request, and every input file by its
// path in its checkout and its sha256. build keeps each keyed picture outside the worktree and, in a checkout that lacks
// one, copies it back only when every input it names still hashes the same here, so a re-prompted @file picture is
// never restored. An inline prompt names no input, so its picture is restored whatever it says. A copy both ways, never a move, and nothing here deletes.
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import { localDir, REPO } from "./lib.mjs";

/** Where pictures are kept: SHIPSHOW_PICTURES_CACHE, else ~/.cache/shipshow/pictures; "off" turns it off (null). */
export const picturesCache = () => process.env.SHIPSHOW_PICTURES_CACHE === "off" ? null : process.env.SHIPSHOW_PICTURES_CACHE || join(homedir(), ".cache", "shipshow", "pictures");

// assets/ folders that are build output or keyed by their own cache (takes: D106), never generated pictures.
const NOT_PICTURES = new Set(["voice", "vendor", "theme"]);
const sha256 = (f) => createHash("sha256").update(readFileSync(f)).digest("hex");

/** A picture tool's key, parsed, or null for anything else (a take's .key is plain text). */
function readKey(f) {
  try {
    const k = JSON.parse(readFileSync(f, "utf8"));
    return k && k.v === 1 && typeof k.tool === "string" && Array.isArray(k.inputs) ? k : null;
  } catch { return null; }
}

/** Every <picture>.key under `root` (paths relative to it) whose picture is beside it. */
function keyedPictures(root, top = true) {
  if (!existsSync(root)) return [];
  const out = [];
  for (const e of readdirSync(root, { withFileTypes: true })) {
    if (e.isDirectory()) {
      if (top && NOT_PICTURES.has(e.name)) continue;
      out.push(...keyedPictures(join(root, e.name), false).map((r) => join(e.name, r)));
    } else if (e.name.endsWith(".key") && existsSync(join(root, e.name.slice(0, -4))) && readKey(join(root, e.name))) {
      out.push(e.name.slice(0, -4));
    }
  }
  return out;
}

/** Copy a picture and then its key (last, so a copy stopped halfway never looks complete), each only if its bytes differ. */
function copyPicture(from, to) {
  for (const f of ["", ".key"]) {
    if (existsSync(to + f) && readFileSync(to + f).equals(readFileSync(from + f))) continue;
    mkdirSync(dirname(to), { recursive: true });
    const tmp = `${to + f}.${process.pid}.tmp`;   // per process: two worktrees storing one picture at once must not share a file
    copyFileSync(from + f, tmp);
    renameSync(tmp, to + f);
  }
}

/** A video's folder in the cache: its path in the repo (videos/x, local/videos/x), so every worktree of the repo shares it;
 *  a video outside the repo (a test's temp folder) gets a folder named by its absolute path's hash, never a path that climbs out. */
function videoKey(dir, repo) {
  const rel = relative(repo, resolve(dir));
  return rel && !rel.startsWith("..") && !isAbsolute(rel) ? rel : join("outside", createHash("sha256").update(resolve(dir)).digest("hex").slice(0, 16));
}

/** Copy every keyed picture in the video's assets/ into the cache. Returns how many were kept. */
export function storePictures(cache, dir, repo = REPO) {
  const assets = join(dir, "assets"), into = join(cache, videoKey(dir, repo));
  const pics = keyedPictures(assets);
  for (const p of pics) copyPicture(join(assets, p), join(into, p));
  return pics.length;
}

const isFile = (f) => existsSync(f) && statSync(f).isFile();

/** Where a keyed input may be here. A repo path is relative to the checkout that made the key, so it is tried in this
 *  checkout and, for a file in that checkout's shared local layer (`local/...`, DESIGN D114), in this run's layer too. */
function inputPaths(input, repo) {
  if (!input.repo_path) return [input.path];
  const paths = [join(repo, input.repo_path)];
  if (input.repo_path.startsWith("local/")) paths.push(join(localDir(), input.repo_path.slice("local/".length)));
  return paths;
}

/** Why a kept picture may not be restored here, or "wait" when an input is a picture of this video not restored yet, or null. */
function staleness(key, assets, repo) {
  for (const input of key.inputs) {
    const named = input.repo_path ?? input.path;
    if (typeof named !== "string" || typeof input.sha256 !== "string") return "its key names an input it cannot check";
    const paths = inputPaths(input, repo);
    const found = paths.filter(isFile);
    const f = found.find((p) => sha256(p) === input.sha256) ?? found[0];   // the copy the key was made from, else any copy
    if (!f) {
      if (!input.repo_path) continue;   // a file outside any checkout (a download): nothing here to compare it with
      if (paths.some((p) => resolve(p).startsWith(resolve(assets) + sep))) return "wait";
      return `its input ${named} is not in this checkout`;
    }
    if (sha256(f) !== input.sha256) return `its input ${named} has changed since it was made`;
  }
  return null;
}

/** Copy back each kept picture this video's assets/ lacks, when its inputs still match. Returns { restored, stale }. */
export function restorePictures(cache, dir, repo = REPO) {
  const assets = join(dir, "assets"), from = join(cache, videoKey(dir, repo));
  let todo = keyedPictures(from).filter((p) => !existsSync(join(assets, p)));
  const restored = [], stale = [];
  // An edit's source can itself be a generated picture: restore in passes until nothing more can be.
  for (let progress = true; todo.length && progress;) {
    progress = false;
    const waiting = [];
    for (const p of todo) {
      const why = staleness(readKey(join(from, p + ".key")), assets, repo);
      if (why === "wait") { waiting.push(p); continue; }
      if (why) { stale.push({ picture: p, why }); continue; }
      copyPicture(join(from, p), join(assets, p));
      restored.push(p);
      progress = true;
    }
    todo = waiting;
  }
  for (const p of todo) stale.push({ picture: p, why: "an input it was made from is a picture of this video that is not here" });
  return { restored, stale };
}
