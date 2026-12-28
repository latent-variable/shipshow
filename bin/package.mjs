#!/usr/bin/env node
// The upload folder for a finished video: the render, a thumbnail and everything YouTube Studio asks for.
//
//   node bin/package.mjs videos/<name> [--to <folder>]
//
// Reads video.json "youtube" (title, description, chapters by scene, tags, studio answers, extra credits), timing.json
// (where each chapter starts), review/credits.txt (the photos and pages to credit, written by `npm run review`) and
// thumbnail.html beside the video (set at 1280 by 720 in headless Chrome), plus thumbnail-b.html and thumbnail-c.html when
// the owner wants YouTube's Test & Compare, which tries up to three thumbnails on one video. Writes, into
// out/publish/<name>/ or --to:
//   <name>.mp4                the render, copied from out/
//   <name>-thumbnail.png      thumbnail.html, rendered (and <name>-thumbnail-b.png, -c.png for the variants)
//   <name>-youtube.txt        title, description with chapters and credits, tags, and Studio's questions
// The rules YouTube enforces are checked before anything is written (youtubeProblems), so a folder never holds a
// description Studio would refuse or chapters it would ignore. Copies only: nothing is moved or deleted.
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { execFileSync } from "node:child_process";
import { isEntry } from "./entry.mjs";
import { REPO, config, die, flag, localConfig, outDir, outName, pageProblem, videoDir, recordStep, missingLocalFiles } from "./lib.mjs";

/** YouTube's Test & Compare tries at most this many thumbnails on one video. */
export const MAX_THUMBNAILS = 3;

/** The thumbnail pages among a video folder's file names: thumbnail.html first, then its variants thumbnail-b.html,
 *  thumbnail-c.html in letter order. Returns { pages, problem }: no thumbnail.html, or more pages than Test & Compare
 *  takes, is a problem, so a folder never asks the owner to upload a thumbnail YouTube cannot use. */
export function thumbnailPages(files) {
  const lettered = files.filter((f) => /^thumbnail-[a-z]\.html$/.test(f)).sort();
  const variants = lettered.filter((f) => /^thumbnail-[bc]\.html$/.test(f));
  const stray = lettered.filter((f) => !variants.includes(f));
  if (stray.length) {
    return { pages: [], problem: `${stray.join(", ")}: the variants are thumbnail-b.html and thumbnail-c.html (Test & Compare takes ${MAX_THUMBNAILS} in all)` };
  }
  if (!files.includes("thumbnail.html")) {
    return { pages: [], problem: "no thumbnail.html: a 1280 by 720 page (publish skill)" + (variants.length ? `; ${variants.join(", ")} are variants of it` : "") };
  }
  const pages = ["thumbnail.html", ...variants];
  return { pages, problem: null };
}

/** The titles Test & Compare tries: youtube.title, then youtube.testTitles (at most two more, none repeating). Each is held
 *  to what YouTube takes and to the person's title tag, so a variant never goes up that the main title could not. Returns
 *  { titles, problems }. */
export function testTitles(yt, tagCheck) {
  const extra = yt.testTitles || [];
  if (!Array.isArray(extra)) return { titles: [yt.title], problems: ["youtube.testTitles must be a list of titles"] };
  const titles = [yt.title, ...extra];
  const problems = [];
  if (titles.length > MAX_THUMBNAILS) problems.push(`${titles.length} titles to test; YouTube's Test & Compare takes at most ${MAX_THUMBNAILS}`);
  if (new Set(titles).size !== titles.length) problems.push("youtube.testTitles repeats a title");
  for (const t of extra) {
    if (typeof t !== "string" || !t) { problems.push("youtube.testTitles holds an empty title"); continue; }
    if (t.length > 100) problems.push(`test title "${t}" is ${t.length} characters; YouTube takes 100`);
    if (/[<>]/.test(t)) problems.push(`test title "${t}" has < or >, which YouTube refuses`);
    const tag = tagCheck(t);
    if (tag) problems.push(`test title "${t}": ${tag}`);
  }
  return { titles, problems };
}

/** "m:ss" (or "h:mm:ss") for a time in seconds, as YouTube writes a chapter. */
export function stamp(seconds) {
  const s = Math.floor(seconds), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${r}` : `${m}:${r}`;
}

/** Chapters from video.json's {"<scene>": "title"} and timing.json's scene starts, in time order. */
export function chapters(timing, byScene = {}) {
  const starts = Object.fromEntries(timing.scenes.map((s) => [s.id, s.start]));
  for (const id of Object.keys(byScene)) if (!(id in starts)) die(`youtube.chapters names scene ${id}, which the video does not have`);
  return Object.entries(byScene).map(([id, title]) => ({ at: starts[id], title })).sort((a, b) => a.at - b.at);
}

/** The words a person's titles always carry: video.json youtube.titleTag, else local/config.json youtube.titleTag for any
 *  video that is not an essay (an essay is the author's own argument); false turns it off for one video. "{model}" in the
 *  tag is video.json builtBy, the model that built the video as its builder recorded it ("(Explained by {model})"), so a
 *  title never names a model that did not make it. Returns the problem, or null. */
export function titleTagProblem(title, own, local, kind, builtBy) {
  const tag = own !== undefined ? own : kind === "essay" ? false : local;
  if (!tag) return null;
  if (tag.includes("{model}") && !(builtBy || "").trim())
    return `video.json has no "builtBy": the builder names the model that built it ("Opus 5.5"), never one it is not`;
  const want = tag.replaceAll("{model}", (builtBy || "").trim());
  return (title || "").includes(want) ? null
    : `the title lacks "${want}" (local/config.json youtube.titleTag; video.json youtube.titleTag false opts one video out)`;
}

/** What YouTube would refuse or ignore: a title over 100 characters or with < or >, a description over 5000, and
 *  chapters that do not start at 0:00, number fewer than three or last under ten seconds (YouTube then shows none). */
export function youtubeProblems({ title, description, chapters: ch, total }) {
  const out = [];
  if (!title) out.push("no title");
  else if (title.length > 100) out.push(`the title is ${title.length} characters; YouTube takes 100`);
  if (/[<>]/.test(title || "") || /[<>]/.test(description || "")) out.push("YouTube refuses < and > in a title or description");
  if ((description || "").length > 5000) out.push(`the description is ${description.length} characters; YouTube takes 5000`);
  if (ch.length) {
    if (Math.floor(ch[0].at) !== 0) out.push(`the first chapter starts at ${stamp(ch[0].at)}; YouTube needs one at 0:00`);
    if (ch.length < 3) out.push(`${ch.length} chapters; YouTube shows chapters only when there are three or more`);
    ch.forEach((c, i) => {
      const end = i + 1 < ch.length ? ch[i + 1].at : total;
      if (end - c.at < 10) out.push(`chapter "${c.title}" lasts ${(end - c.at).toFixed(1)} s; YouTube needs ten or more`);
    });
  }
  return out;
}

/** Every GitHub repository a text links, as "owner/repo", once each. GitHub's own paths (github.com/features, /orgs/x) are
 *  not repositories. */
export function githubRepos(text) {
  const notRepos = new Set(["features", "orgs", "sponsors", "topics", "marketplace", "settings", "apps", "about", "pricing", "login"]);
  const found = new Set();
  for (const m of text.matchAll(/github\.com\/([A-Za-z0-9-]+)\/([A-Za-z0-9._-]+)/g)) {
    const repo = m[2].replace(/\.git$/, "").replace(/[.]+$/, "");
    if (!notRepos.has(m[1].toLowerCase()) && repo) found.add(`${m[1]}/${repo}`);
  }
  return [...found];
}

/** Warnings for linked repositories a viewer cannot open: private ones (doom-weights went up linking a private repo, and
 *  its end card's link was a 404 until the owner made it public, 2026-11-05), and ones the lookup could not see. A warning,
 *  never a stop: a repo is usually made public at upload, after the folder is made. `visibility(repo)` returns "PUBLIC",
 *  "PRIVATE", "INTERNAL" or null when it cannot tell. */
export function repoWarnings(repos, visibility) {
  const out = [];
  for (const r of repos) {
    const v = visibility(r);
    if (v === "PUBLIC") continue;
    out.push(v ? `github.com/${r} is ${v.toLowerCase()}: make it public before the upload, or viewers following the link get a 404`
      : `github.com/${r}: could not check that it is public (gh missing, signed out, or no such repo); open the link signed out before the upload`);
  }
  return out;
}

export function ghVisibility(repo) {
  try {
    return execFileSync("gh", ["repo", "view", repo, "--json", "visibility", "-q", ".visibility"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], timeout: 20000 }).trim() || null;
  } catch {
    return null;
  }
}

/** The description as pasted into Studio: the text, the chapters, sources, then credits. */
/** A clone or an invented voice is credited by name: `sources.md` must name the voice `video.json` uses, so credits written
 *  for an earlier voice are caught (eth-is-false's still named its first narrator after the third cut replaced it,
 *  2026-10-28). Kokoro's voices and OmniVoice's built-in ones are exempt, but a local recording (`cfg.omni.wav`, which
 *  config() resolves before the built-in registry) is a clone even when it shares a built-in's name (2026-12-19).
 *  Returns the problem, or null. */
export function voiceCreditProblem(cfg, sourcesText, builtIn) {
  const engine = cfg.engine || "kokoro";
  const isClone = Boolean(cfg.omni?.wav);
  if (engine === "kokoro" || !cfg.voice || (!isClone && cfg.voice in builtIn)) return null;
  // A name is a whole name: "lino" is not mentioned by "lino-long".
  if (new RegExp(`(?<![\\w-])${cfg.voice.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\w-])`).test(sourcesText)) return null;
  return `sources.md never names the voice "${cfg.voice}" that video.json uses: say what it is (a clone, or an invented voice and how it was made), so the credits match the narration`;
}

/** A video that shows third-party pictures (screenshots, Commons portraits) owes them credit lines, which only `npm run review`
 *  writes (review/credits.txt). Without the file the description would go out with none of them and nothing would say so: a
 *  fresh worktree packaged qwen-phones-home 560 characters short, 2026-10-29. null when there is nothing to owe or it is there. */
export function creditsProblem(scenesHtml, hasCreditsFile, olderThanScenes = false) {
  const owed = /\bdata-(?:shot|commons)=/.test(scenesHtml || "");
  if (!owed) return null;
  if (!hasCreditsFile) return "review/credits.txt is missing, and the video shows screenshots or portraits that need credit: npm run review first";
  // scenes.html changed after the credits were written: a picture added since would go uncredited
  return olderThanScenes ? "review/credits.txt is older than scenes.html, so a screenshot or portrait added since would go uncredited: npm run review first" : null;
}

export function descriptionText(yt, ch, credits) {
  const parts = [[].concat(yt.description || []).join("\n\n")];
  if (ch.length) parts.push(ch.map((c) => `${stamp(c.at)} ${c.title}`).join("\n"));
  if (yt.sources?.length) parts.push(["Sources", ...yt.sources].join("\n"));
  const lines = [...(yt.credits || []), ...credits];
  if (lines.length) parts.push(["Credits", ...lines].join("\n"));
  return parts.filter(Boolean).join("\n\n");
}

if (isEntry(import.meta.url)) {
  const started = Date.now();
  const dir = videoDir(process.argv[2]);
  const cfg = config(dir);
  const yt = cfg.youtube;
  if (!yt) die(`${dir}/video.json has no "youtube": give it a title and a description, and chapters if you want them (explainer-video, *Publish*)`);
  const name = outName(dir);
  const render = join(outDir(), `${name}.mp4`);
  if (!existsSync(render)) die(`no render at ${render}: npm run render -- ${process.argv[2]}`);
  const stalePage = pageProblem(dir, { settings: false });
  if (stalePage) die(`not packaged: ${stalePage}`);
  if (statSync(render).mtimeMs < statSync(join(dir, "index.html")).mtimeMs) die(`the render is older than the page it shows (index.html): render again before packaging`);
  const timingFile = join(dir, "timing.json");
  if (!existsSync(timingFile)) die(`no timing.json in ${dir}: npm run voice -- ${process.argv[2]}`);
  const timing = JSON.parse(readFileSync(timingFile, "utf8"));
  if (statSync(timingFile).mtimeMs > statSync(render).mtimeMs) die(`the render is older than the timing: render again before packaging`);
  const ch = chapters(timing, yt.chapters);
  const creditsFile = join(dir, "review", "credits.txt");
  const scenesFile = join(dir, "scenes.html");
  const hasCredits = existsSync(creditsFile);
  const owed = creditsProblem(existsSync(scenesFile) ? readFileSync(scenesFile, "utf8") : "", hasCredits,
    hasCredits && existsSync(scenesFile) && statSync(scenesFile).mtimeMs > statSync(creditsFile).mtimeMs);
  if (owed) die(`not packaged: ${owed}`);
  const credits = existsSync(creditsFile) ? readFileSync(creditsFile, "utf8").split("\n").map((l) => l.trim()).filter(Boolean) : [];
  const description = descriptionText(yt, ch, credits);
  const problems = youtubeProblems({ title: yt.title, description, chapters: ch, total: timing.total });
  if (problems.length) die(`not packaged, YouTube would refuse or ignore it:\n  ${problems.join("\n  ")}`);
  const tagCheck = (t) => titleTagProblem(t, yt.titleTag, localConfig().youtube?.titleTag, cfg.kind, cfg.builtBy);
  const tagProblem = tagCheck(yt.title);
  if (tagProblem) die(`not packaged: ${tagProblem}`);
  const { titles, problems: titleProblems } = testTitles(yt, tagCheck);
  if (titleProblems.length) die(`not packaged:\n  ${titleProblems.join("\n  ")}`);
  const builtIn = JSON.parse(readFileSync(join(REPO, "bin", "omnivoice-voices.json"), "utf8")).builtIn;
  const voiceProblem = voiceCreditProblem(cfg, existsSync(join(dir, "sources.md")) ? readFileSync(join(dir, "sources.md"), "utf8") : "", builtIn);
  if (voiceProblem) die(`not packaged: ${voiceProblem}`);
  const { pages: thumbPages, problem: thumbProblem } = thumbnailPages(readdirSync(dir));
  if (thumbProblem) die(`not packaged, in ${dir}: ${thumbProblem}`);
  for (const page of thumbPages) {
    const missing = missingLocalFiles(readFileSync(join(dir, page), "utf8"), dir);
    if (missing.length) die(`not packaged: ${page} draws files that are not here (a generated asset is not committed: make it again, its prompt is beside the page):\n  ${missing.join("\n  ")}`);
  }

  const linked = githubRepos(`${description}\n${existsSync(scenesFile) ? readFileSync(scenesFile, "utf8") : ""}`);
  const repoWarned = repoWarnings(linked, ghVisibility);
  for (const w of repoWarned) console.warn(`WARNING ${w}`);

  const to = resolve(flag("to") || join(outDir(), "publish", name));
  // thumbnail.html becomes <name>-thumbnail.png; thumbnail-b.html becomes <name>-thumbnail-b.png.
  const thumbs = thumbPages.map((p) => join(to, `${name}-${p.replace(/\.html$/, ".png")}`));
  // A folder packaged before can hold a variant this version no longer makes (a dropped thumbnail-b.html, repackaged
  // into the same folder): refused by name, never deleted, so the upload folder never offers a retired thumbnail (#300).
  const generated = new RegExp(`^${name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}-thumbnail(-[bc])?\\.png$`);
  const current = thumbs.map((t) => basename(t));
  const retired = existsSync(to) ? readdirSync(to).filter((f) => generated.test(f) && !current.includes(f)) : [];
  if (retired.length) die(`not packaged: ${to} holds thumbnails this version no longer makes (${retired.join(", ")}); package into a fresh folder with --to <folder>`);
  mkdirSync(to, { recursive: true });
  const { chromePath } = await import("./shot.mjs");
  const { default: puppeteer } = await import("puppeteer-core");
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: ["--hide-scrollbars", "--allow-file-access-from-files"] });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 });
    for (const [i, p] of thumbPages.entries()) {
      await page.goto(pathToFileURL(join(dir, p)).href, { waitUntil: "networkidle0" });
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: thumbs[i], clip: { x: 0, y: 0, width: 1280, height: 720 } });
    }
  } finally {
    await browser.close();
  }
  copyFileSync(render, join(to, `${name}.mp4`));

  const length = stamp(timing.total);
  const studio = Object.entries(yt.studio || {}).map(([k, v]) => `  ${k}: ${v}`);
  const txt = [
    name,
    "",
    `Video rendered:    ${new Date(statSync(render).mtimeMs).toLocaleDateString("en-CA")}`,
    `Length:            ${length}`,
    "",
    "Files in this folder",
    `  ${name}.mp4            the video to upload`,
    ...(thumbs.length === 1
      ? [`  ${basename(thumbs[0])}  its thumbnail`]
      : [...thumbs.map((t) => `  ${basename(t)}  a thumbnail`),
         `  Studio: upload the first as the thumbnail, then Test & Compare with all ${thumbs.length}`]),
    "",
    ...(repoWarned.length ? ["Before you upload", ...repoWarned.map((w) => `  ${w}`), ""] : []),
    ...(studio.length ? ["What Studio asks", ...studio, ""] : []),
    "TITLE",
    "",
    yt.title,
    ...(titles.length > 1 ? ["", "Test & Compare these titles too (the one above goes up first)", ...titles.slice(1).map((t) => `  ${t}`)] : []),
    ...(yt.alternatives?.length ? ["", "Other titles considered", ...yt.alternatives.map((t) => `  ${t}`)] : []),
    "",
    "DESCRIPTION",
    "",
    description,
    "",
    ...(yt.tags?.length ? ["TAGS", "", yt.tags.join(", "), ""] : []),
  ].join("\n");
  writeFileSync(join(to, `${name}-youtube.txt`), txt);
  console.log(`${to}\n  ${name}.mp4, ${thumbs.map((t) => basename(t)).join(", ")}, ${name}-youtube.txt (${ch.length} chapters, description ${description.length} characters)`);
  recordStep(dir, "package", started);
}
