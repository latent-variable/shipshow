// When the voice reaches a word: the one clock behind data-cue, a Blender scene's beats and the captions.
import { die, norm, round } from "./lib.mjs";

const CUE_LEAD = 0.15;      // a piece lands just before its word, so the eye gets there with the ear

/** The time of each word of a sentence when it was timed from what was heard (bin/voice.mjs, Whisper), else null. */
export const heardAts = (s) => (s.words?.length === s.text.split(" ").length ? s.words.map((x) => x.at) : null);

/** Every word of a scene with the time the voice reaches it: when Whisper heard it, else its share of its sentence's letters. */
export function wordTimes(scene) {
  const out = [];
  for (const s of scene.sentences) {
    const words = s.text.split(" ");
    const heard = heardAts(s);
    const total = s.text.replace(/\s/g, "").length || 1;
    let before = 0;
    words.forEach((w, k) => {
      out.push({ word: w, at: heard ? heard[k] : s.start + (before / total) * s.duration });
      before += w.length;
    });
  }
  return out;
}

/** Seconds on the video's timeline for a cue: "word", "word#2" or "+1.5" into the scene. Stops on a word the scene never says. */
export function cueTime(scene, cue, where) {
  if (/^\+\d+(\.\d+)?$/.test(cue)) return round(scene.start + parseFloat(cue));
  const [word, nth = "1"] = cue.split("#");
  const hits = wordTimes(scene).filter((w) => norm(w.word).startsWith(norm(word)));
  if (hits.length < +nth) die(`${where}: data-cue="${cue}", but scene ${scene.id} says "${word}" ${hits.length} time(s)`);
  // A bare word that occurs more than once lands on the first, which is easy to miss
  // ("picture" also matches "pictures"): say so, and how to pick another.
  if (!cue.includes("#") && hits.length > 1) {
    console.warn(`${where}: data-cue="${cue}" matches ${hits.length} words (${hits.map((h) => h.word).join(", ")}); landing on the first. Add #2, #3... to pick another.`);
  }
  return round(Math.max(scene.start + 0.1, hits[+nth - 1].at - CUE_LEAD));
}
