"""Subtitles, quiet: one line, low, in the film's own book face and no box: light in the dark, plain dark ink on paper. A separate file, never the master."""
import os
from kit.cut import FPS



def cards(cut):
    """(first frame, last frame, words): break at stops first, then at commas, then where the line is full."""
    out, most = [], cut.d["film"].get("line", 44)
    for v in cut.voice.values():
        run = []
        def close():
            if run:
                out.append([v["at"] + run[0]["at"], v["at"] + run[-1]["end"], " ".join(w["w"] for w in run)])
                run.clear()
        ws = v["words"]
        for i, w in enumerate(ws):
            run.append(w)
            n = len(" ".join(x["w"] for x in run))
            left = 0                                                  # letters to the end of this sentence
            for x in ws[i + 1:]:
                left += len(x["w"]) + 1
                if x["w"][-1] in ".?!":
                    break
            nxt = ws[i + 1]["at"] - w["end"] if i + 1 < len(ws) else 9
            if w["w"][-1] in ".?!" or (w["w"][-1] == "," and n > 16 and left > 8) or (nxt > .5 and n > 12) or (left and n + len(ws[i + 1]["w"]) + 1 > most) or (n > 26 and left > 12 and n + left > most and w["w"].lower() not in ("a", "an", "the", "of", "in", "to", "and", "that", "its", "is", "at", "an")):
                close()
        close()
    for a, b in zip(out, out[1:]):
        a[1] = min(max(a[1] + .35, a[0] + .9), b[0] - .04)
    out[-1][1] += .4
    return [(round(a * FPS), round(b * FPS), s) for a, b, s in out]


def srt(cut, path):
    f = lambda n: "%02d:%02d:%02d,%03d" % (n // FPS // 3600, n // FPS // 60 % 60, n // FPS % 60, n % FPS * 1000 // FPS)
    open(path, "w").write("".join(f"{i + 1}\n{f(a)} --> {f(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(cards(cut))))
