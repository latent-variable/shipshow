"""A phone on a night table. Somebody says something to one person. args: go, dur, lamp"""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer

SAY = ("I haven't told anyone.", "You're the first.")
SRC = """
#define BOUNCES 2
uniform sampler2D scr;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; float g = vn(vec2(p.x * 9., p.z * 130.)) * .6 + .4 * vn(vec2(p.x * 2., p.z * 30.)); put(h, t, vec3(0, 1, 0), vec3(.13, .070, .040) * (.55 + .8 * g), .30, .05); }
  vec3 c = vec3(0, .035, 0); if (box(ro, rd, c, vec3(.46, .035, .92), h.t, t, n)) { p = ro + rd * t; put(h, t, n, vec3(.012), .12, .05); if (n.y > .5) { vec2 u = vec2(p.x / .86 + .5, p.z / 1.78 + .5); if (u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) { vec3 k = texture(scr, u).rgb; h.emi = pow(k, vec3(2.2)) * 2.6; h.alb = vec3(.006); } } }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h, {}); self.look = dict(exposure=1.15, vignette=.5, grain_=.028, bloom=.12, halation=.03); self.last = None

    def panel(self, t):
        u = t - self.a["go"]; k = float(ease(u / .45)) if u > 0 else 0.; L = lambda: Layer(860, 1780); W = np.zeros((1780, 860, 3), "f4") + np.array([.10, .135, .20], "f4"); y = 1500 - 420 * k; b = Layer(860, 1780); b.u = 1.; x0 = 90; b.d.rounded_rectangle if hasattr(b, "d") else None
        import PIL.Image as I, PIL.ImageDraw as D
        m = I.new("L", (860, 1780), 0); d = D.Draw(m); d.rounded_rectangle((60, y, 820, y + 270), 56, fill=255); f = np.asarray(m, "f4")[..., None] / 255; col = np.array([.17, .22, .30], "f4") * (1 - k) + np.array([.60, .72, .86], "f4") * k; W = W * (1 - f) + f * col; tm = typeset.mask(860, 1780, [(SAY[0], "wheel", 84, 100, y + 108, "ls"), (SAY[1], "wheel", 84, 100, y + 206, "ls")])
        tm = np.asarray(tm, "f4"); tm = (tm if tm.max() <= 1 else tm / 255); tm = tm[..., None] if tm.ndim == 2 else tm[..., :1]; W = W * (1 - tm) + tm * (np.array([.90, .92, .95], "f4") * (1 - k) + np.array([.03, .05, .09], "f4") * k)
        if u > .75: q = float(ease((u - .75) / .3)); s = np.asarray(typeset.mask(860, 1780, [("Sent", "wheel", 62, 806, y + 350, "rs")]), "f4"); s = (s if s.max() <= 1 else s / 255); s = s[..., None] if s.ndim == 2 else s[..., :1]; W = W * (1 - s * q) + s * q * .62
        return (np.clip(W, 0, 1) * 255).astype("u1")

    def cam(self, t):
        k = t / self.a["dur"]; return dict(pos=np.array([.62 - .06 * k, 1.62 - .05 * k, 1.62 - .10 * k]) + drift(t, .004, 6), at=[.02, .0, .24], fov=38, focus=2.05, ap=.022, roll=-.10)

    def frame(self, t, dt, spp, n):
        p = self.panel(t); self.s.set_tex("scr", p); x = self.s.render(self.cam, t, dt, spp, [((-2.6, 2.2, -1.4), .6, (1.1, 1.5, 2.3), None, -1)], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
