"""The ledger as a landscape: the real block the note is in, printed out, thirty-two bytes a line, to the horizon."""
import json
import os
import numpy as np
from kit import gl, typeset
from kit.look import drift, keys

HERE = os.path.dirname(os.path.abspath(__file__))
TW, TH, ROWS, LEAD = 4096, 8192, 160, 51.2
SRC = """
#define BOUNCES 2
#define SKY(d) mix(vec3(.0030, .0042, .0075), vec3(.0006, .0009, .0020), smoothstep(0., .35, d.y))
uniform sampler2D ta, tb;
float Hf(vec2 p) { float l = p.y / 2.; float fold = abs(fract(p.y * .75) - .5) * 2.;       // fan-fold: a crease every sheet
  float d = length(p - vec2(.1, 0.)); float hill = smoothstep(1.2, 9., d);
  float s = floor(p.x + .5); float e = abs(p.x - s);
  return hill * (1.15 * (fbm(p * .13 + 2.) - .45) * 2.4) + .016 * fold + .05 * smoothstep(.40, .5, e) * vn(vec2(p.y * .9, s * 7.)) - .045 * smoothstep(.488, .498, e) + .012 * vn(p * 3.); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = rd.y > -.02 ? .01 : .002, lt = 0., d, ld = 0.; bool ok = false; float mx = min(h.t, 60.);
  if (rd.y > 0. && ro.y > 2.6) return; if (rd.y > .5) return;
  for (int i = 0; i < 150 && t < mx; i++) { vec3 p = ro + rd * t; d = p.y - Hf(p.xz); if (d < .0004 * t) { ok = true; break; } lt = t; ld = d; t += max(d * .55, .0015 * t + .0005); }
  if (!ok || t >= mx) return;
  float a = lt, b = t; for (int i = 0; i < 6; i++) { float m = .5 * (a + b); vec3 p = ro + rd * m; if (p.y < Hf(p.xz)) b = m; else a = m; } t = b;
  vec3 p = ro + rd * t; vec2 e = vec2(.004 + .001 * t, 0); vec3 n = normalize(vec3(Hf(p.xz - e.xy) - Hf(p.xz + e.xy), 2. * e.x, Hf(p.xz - e.yx) - Hf(p.xz + e.yx)));
  float s = floor(p.x + .5); vec2 uv = vec2(p.x - s + .5, p.z * .5 + (s == 0. ? .5 : h1(s) * .97)); float lod = log2(max(1., t * 2. * tan(cq0.x * PI / 360.) / R.y * 4096. / max(.15, -dot(n, rd)) * .55));
  float m = s == 0. && abs(p.z) < 1. ? textureLod(ta, uv, lod).r : textureLod(tb, uv, lod).r;
  float hole = 0.; float hx = abs(uv.x - .5); if (hx > .455) { vec2 c = vec2((hx - .478) , (fract(p.z * 24.) - .5) / 24.); hole = smoothstep(.0085, .0065, length(c)); }
  float bar = smoothstep(.48, .52, fract(p.z * 13.333)) * .035;
  vec3 paper = vec3(.80, .81, .78) - vec3(bar * 1.2, bar * .2, bar * .9) + .03 * (vn(p.xz * 160.) - .5);
  put(h, t, n, mix(paper, vec3(.03, .03, .04), m * .93) * (1. - .92 * hole), .75, .02); }
"""


def dump(raw, start, rows, blank=()):
    out = []
    for i in range(rows):
        o = start + 32 * i
        b = raw[o:o + 32]
        out.append(f"{o:08x}  " + " ".join(b[k:k + 2].hex() for k in range(0, 32, 2)) + "  |" + "".join(chr(c) if 32 <= c < 127 else "." for c in b) + "|")
    return out


def sheets():
    f = os.path.join(HERE, "..", "cache", "ledger.npz")
    if not os.path.exists(f):
        raw = open(os.path.join(HERE, "..", "data", "block.bin"), "rb").read()
        at = raw.find(b"MSG from LB")
        n = len(dump(raw, 0, 1)[0])
        pitch = TW * .90 / n
        o = []
        for start, seed in ((at - 32 * (ROWS // 2), 1), (at - 32 * 900, 2)):
            m = typeset.typed(TW, TH, dump(raw, start, ROWS), int(pitch / .6), TW * .05 + pitch / 2, LEAD * .7, LEAD, seed, "line", pitch, .5)
            o.append((typeset.ink(m, seed, .2, .9, 1.5) * 255).astype("u1"))
        np.savez(f, *o)
    z = np.load(f)
    return z["arr_0"], z["arr_1"]


class Shot:
    def __init__(self, w, h, a):
        self.a, x = a, sheets()
        self.s = gl.Scene(SRC, w, h, dict(ta=x[0], tb=x[1]))
        self.look = dict(exposure=1.5, bloom=.06, halation=.05, vignette=.55, grain_=.030, tint=(.94, 1., 1.10), sat=.9)

    def cam(self, t):
        d = self.a.get("dur", 5.)
        if self.a.get("cam") == "still":            # upright, for half a frame
            return dict(pos=np.array([.30, .78, 1.55 - .10 * t / d]) + drift(t, .006, 3), at=[.42, .22, -4.], fov=46, focus=2.0, ap=.010)
        k = np.clip(t / d, 0, 1)
        pos = keys(k, (0, (.330, .175, .115)), (.30, (.325, .190, .130)), (1, (-.10, 1.05, 2.05)))
        at = keys(k, (0, (.262, .0, -.012)), (.30, (.270, .0, -.012)), (1, (.60, .22, -5.5)))
        f = keys(k, (0, (.226,)), (.30, (.243,)), (1, (2.6,)))[0]
        return dict(pos=pos + drift(t, .004 + .02 * k, 2), at=at, fov=40, focus=f, ap=.0022 + .013 * max(0, k - .3))

    def frame(self, t, dt, spp, n):
        L = [((-22, 11, -24), 1.6, (1500, 1720, 2150), None, -1), ((.9, .8, -.9), .10, (.55, .62, .75), None, -1), ((7.5, 2.4, -26), .1, (20, .8, .25), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, seed=n)
        return gl.lamp(x, self.cam(t), (.62, 3.35, -26) if self.a.get("cam") == "still" else (7.5, 2.4, -26), 1.)
