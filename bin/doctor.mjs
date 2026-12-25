// Say what this machine is missing, and the command that fixes each. Installs nothing.
//   node bin/doctor.mjs
// The last check voices one word with Kokoro for real; the first run downloads the model
// (about 340 MB, into ~/.cache/hyperframes/tts).
//   node bin/doctor.mjs --hearback    also checks the optional hear-back check (faster-whisper), and hears
//                                     one word back (downloads its model, about 480 MB, on the first run)
//   node bin/doctor.mjs --omnivoice   also checks the optional OmniVoice engine, and voices one
//                                     word with it (downloads its model, about 1.5 GB, on the first run)
//   node bin/doctor.mjs --drama       also checks the optional Drama 3 engine (.venv-drama), and voices one
//                                     word with it (downloads its model, about 20 GB, unless it is already on disk)
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { writeFileSync } from "node:fs";
import { DRAMA, DRAMA_PY, HF, REPO, VENV_PY, localConfig, ttsEnv } from "./lib.mjs";
import { MAX, MIN, pythonVersion, supportedPython } from "./python.mjs";
import { hearbackAvailable } from "./hearback.mjs";
import { findBlender } from "./blender.mjs";

let bad = 0;
const check = (name, ok, fix) => {
  console.log(`${ok ? "ok  " : "MISS"}  ${name}${ok ? "" : `\n      fix: ${fix}`}`);
  if (!ok) bad++;
  return ok;
};
// OmniVoice is optional: its lines only count against the machine when asked for with --omnivoice.
const wantOmni = process.argv.includes("--omnivoice");
const wantHear = wantOmni || process.argv.includes("--hearback");
const optional = (name, ok, fix, want = wantOmni) => {
  console.log(`${ok ? "ok  " : want ? "MISS" : "opt "}  ${name}${ok ? "" : `\n      fix: ${fix}`}`);
  if (!ok && want) bad++;
  return ok;
};
const has = (cmd, args = ["-version"]) => spawnSync(cmd, args, { stdio: "ignore" }).status === 0;

check(`Node.js 22 or newer (have ${process.versions.node})`, +process.versions.node.split(".")[0] >= 22, "install Node.js 22+ (https://nodejs.org)");
check("ffmpeg, for rendering", has("ffmpeg"), "brew install ffmpeg   (or your platform's package)");
check("HyperFrames and GSAP", existsSync(HF), "npm install");
const py = process.env.HYPERFRAMES_PYTHON || VENV_PY;
const venv = check(`Python for Kokoro (${py})`, existsSync(py), "npm run setup");
if (venv) {
  const have = pythonVersion(py);
  check(`Python ${MIN.join(".")} to ${MAX.join(".")} for Kokoro (have ${have || "unknown"})`, !!have && supportedPython(have),
    process.env.HYPERFRAMES_PYTHON ? `HYPERFRAMES_PYTHON points at a Python outside ${MIN.join(".")} to ${MAX.join(".")}: point it at one in range` : `kokoro-onnx 0.6.1 does not support this Python: install one in range (brew install python@3.12), remove .venv yourself, and run npm run setup`);
  const mods = spawnSync(py, ["-c", "import kokoro_onnx, soundfile, espeakng_loader; print(espeakng_loader.get_data_path())"], { encoding: "utf8" });
  if (check("kokoro-onnx and soundfile", mods.status === 0 && mods.stdout.trim().length > 0, "npm run setup")) {
    // espeak-ng keeps its data path in a fixed-size buffer: a long one is cut short and
    // fails as "No such file or directory" on .../phontab.
    const data = mods.stdout.trim();
    check(`espeak data path is short enough (${data.length} characters)`, data.length < 160,
      "make the venv somewhere with a shorter path and set HYPERFRAMES_PYTHON to its python");
  }
}
if (venv) {
  const hear = optional("Hear-back check, which catches a dropped or mangled word without a listen (faster-whisper)", hearbackAvailable(py),
    "npm run setup:hearback", wantHear);
  if (hear && wantHear) {
    const dir = mkdtempSync(join(tmpdir(), "hb-"));
    const wav = join(dir, "ready.wav");
    const say = spawnSync(HF, ["tts", "Ready.", "-o", wav, "--json"], { env: ttsEnv(), encoding: "utf8" });
    const r = say.status === 0 ? spawnSync(py, [join(REPO, "bin", "hearback.py"), wav], { encoding: "utf8" }) : say;
    optional("Hear-back hears a word", r.status === 0 && /ready/i.test(r.stdout), (r.stderr || r.stdout || "").trim().slice(-400), true);
  }
}
if (venv) {
  const arm = process.platform === "darwin" && process.arch === "arm64";
  const omni = arm && spawnSync(py, ["-c", "import mlx_audio"], { stdio: "ignore" }).status === 0;
  optional("OmniVoice engine, for higher-quality and cloned voices (Apple Silicon)", omni,
    arm ? "npm run setup:omnivoice" : "OmniVoice runs on MLX, which needs a Mac with Apple Silicon; Kokoro works anywhere");
  if (omni && wantOmni) {
    const dir = mkdtempSync(join(tmpdir(), "ov-"));
    const spec = join(dir, "jobs.json"), wav = join(dir, "doctor.wav");
    writeFileSync(spec, JSON.stringify({ speed: 1.25, voice: { name: "caro_davy" }, cache: dir, jobs: [{ text: "Ready.", wav, seed: 1 }] }));
    const r = spawnSync(py, [join(REPO, "bin", "omnivoice.py"), spec], { encoding: "utf8" });
    optional("OmniVoice speaks", r.status === 0 && existsSync(wav), (r.stderr || r.stdout || "").trim().slice(-400));
  }
}
// Drama 3 is optional too, in its own venv (DESIGN D55).
const wantDrama = process.argv.includes("--drama");
{
  const arm = process.platform === "darwin" && process.arch === "arm64";
  const dpy = process.env.SHIPSHOW_DRAMA_PYTHON || DRAMA_PY;
  const ready = arm && existsSync(dpy) && spawnSync(dpy, ["-c", "import mlx_audio.tts.models.fish_drama3, faster_whisper, soundfile"], { stdio: "ignore" }).status === 0;
  optional("Drama 3 engine, for a directed and cloned voice (Apple Silicon)", ready,
    arm ? "npm run setup:drama" : "Drama 3 runs on MLX, which needs a Mac with Apple Silicon", wantDrama);
  if (ready && wantDrama) {
    const model = process.env.SHIPSHOW_DRAMA_MODEL || localConfig().dramaModel;
    if (model) optional(`Drama 3 model at ${model}`, existsSync(join(model, "config.json")), `download it: hf download ${DRAMA.repo} --local-dir ${model}`, true);
    else console.log(`note  Drama 3 downloads its model (about 20 GB, ${DRAMA.repo}) on first use; local/config.json "dramaModel" names a folder that already holds it`);
    const vm = spawnSync("vm_stat", { encoding: "utf8" }).stdout || "";
    const page = +(vm.match(/page size of (\d+)/)?.[1] || 0);
    const pages = [...vm.matchAll(/Pages (free|inactive|speculative):\s+(\d+)/g)].reduce((n, m) => n + +m[2], 0);
    const gb = Math.round((page * pages) / 1e9);
    // The same escape hatch bin/drama.py honours: a forced run is not a failure here either.
    const forced = process.env.SHIPSHOW_DRAMA_FORCE === "1";
    optional(`Memory for Drama 3: about 40 GB free (have ${gb})${forced && gb < 40 ? ", forced by SHIPSHOW_DRAMA_FORCE=1" : ""}`,
      gb >= 40 || forced, "close what holds memory (mlx-stop unloads mlx-serve), or set SHIPSHOW_DRAMA_FORCE=1", true);
    const dir = mkdtempSync(join(tmpdir(), "dr-"));
    const spec = join(dir, "jobs.json"), wav = join(dir, "doctor.wav");
    writeFileSync(spec, JSON.stringify({ speed: 1, voice: { name: "caro_davy" }, model: model ? { path: model } : DRAMA, hearback: true, jobs: [{ text: "[cheerful] Ready.", plain: "Ready.", wav, seed: 1 }] }));
    const r = spawnSync(dpy, [join(REPO, "bin", "drama.py"), spec], { encoding: "utf8" });
    optional("Drama 3 speaks", r.status === 0 && existsSync(wav), (r.stderr || r.stdout || "").trim().slice(-400), true);
  }
}
{
  const b = findBlender();   // optional: only a video with a data-blender scene needs it (DESIGN D121)
  optional(`Blender, for 3D scenes${b.version ? ` (have ${b.version})` : ""}`, !b.why, b.why, false);
}
if (!bad) {
  const wav = join(mkdtempSync(join(tmpdir(), "kx-")), "doctor.wav");
  const r = spawnSync(HF, ["tts", "Ready.", "-o", wav, "--json"], { env: ttsEnv(), encoding: "utf8" });
  check("Kokoro speaks", r.status === 0 && existsSync(wav), (r.stdout || r.stderr || "").trim().slice(-400));
}
console.log(bad ? `\n${bad} thing(s) to fix.` : "\nReady: npm run make -- videos/how-it-works");
process.exit(bad ? 1 : 0);
