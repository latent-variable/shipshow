"""Subtitles, quiet: one line, low, in the film's own book face and no box: light in the dark, plain dark ink on paper. A separate file, never the master."""
import os
import subprocess
import cv2
import numpy as np
from kit import typeset
from kit.caption import light, put
from kit.cut import FPS

FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]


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


def burn(cut, lst, wav, out, enc):
    w, h = cut.d["film"]["size"]
    y0, hh = int(h * .795), int(h * .20)
    art = {}
    cs = cards(cut)
    srt(cut, os.path.splitext(out)[0].replace("-subs", "") + ".srt")
    rd = subprocess.Popen(FF + ["-f", "concat", "-safe", "0", "-i", lst, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(FF + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv", *enc, out], stdin=subprocess.PIPE)
    where, tone = {}, {}
    for s in cut.shots:
        where.update({f: s for f in range(s["f0"], s["f1"])})
    n = 0
    while True:
        b = rd.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        c = next((c for c in cs if c[0] <= n < c[1]), None)
        s = where.get(n, {})
        if s.get("shade"):                                            # a page that is type to its foot: for this whole shot the light falls off before the bottom
            x = np.frombuffer(b, "u1").reshape(h, w, 3).astype("f4"); u = np.clip((np.arange(h) / h - .52) / .38, 0, 1); b = (x * (1 - .88 * u * u * (3 - 2 * u))[:, None, None] + .5).astype("u1").tobytes()
        if c and s.get("subs") != "off":
            v = s.get("subs"); dx = 0
            if isinstance(v, list): dx, v = int((v[0] - .5) * w), v[1]            # "top", a height, or a place
            y0 = int(h * -.035) if v == "top" else int(h * (v - .10)) if isinstance(v, float) else int(h * .795)
            if c not in art:
                m = typeset.mask(w, hh, [(c[2], "book", int(h * .050), w // 2, hh // 2, "mm")])
                m = np.maximum(m, .55 * cv2.GaussianBlur(m, (0, 0), 1.0))
                art[c] = m[..., None], np.clip(cv2.GaussianBlur(np.clip(cv2.GaussianBlur(m, (0, 0), 14) * 5, 0, 1), (0, 0), 13) * 1.15 + cv2.GaussianBlur(m, (0, 0), 4) * .8, 0, 1)[..., None]
            m, sh = [np.roll(q, dx, 1) for q in art[c]] if dx else art[c]
            k = min(1, (n - c[0] + 1) / 3, (c[1] - n) / 3)
            x = np.frombuffer(b, "u1").reshape(h, w, 3).copy()
            o = max(0, -y0); y1 = min(h, y0 + hh); m, sh = m[o:y1 - y0], sh[o:y1 - y0]; z = x[y0 + o:y1].astype("f4")
            q = (c, s["id"])
            if q not in tone: tone[q] = s["ink"] == "dark" if "ink" in s else False if "light" in s and c[0] >= cut.t(s["light"]) * FPS else light(z, sh)                  # once for each line in each shot, so that it never changes while it is read
            x[y0 + o:y1] = put(z, m, sh * k, k, tone[q])
            b = x.tobytes()
        wr.stdin.write(b)
        n += 1
    wr.stdin.close()
    assert wr.wait() == 0
