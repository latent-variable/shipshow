"""The title: letters cut clean through a steel plate, with a light behind them. The dot of the question mark was already lit."""
import numpy as np
from kit import gl, typeset
from kit.look import drift, keys

W, H = 4096, 2304
SRC = """
#define BOUNCES 2
uniform sampler2D ti;
float M(vec2 p) { return texture(ti, vec2(p.x / 4. + .5, .5 - p.y / 2.25)).r; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = -ro.z / rd.z; if (t < 1e-4 || t >= h.t) return; if (ro.z < 0.) return; vec3 p = ro + rd * t; const float D = .085;
  if (M(p.xy) < .5) { float ed = smoothstep(.02, .5, M(p.xy)); float s = fbm(vec2(p.x * 2.5, p.y * 150.)), s2 = vn(vec2(p.x * 9., p.y * 420.)); vec2 e = vec2(.003, 0); vec2 g = vec2(M(p.xy - e.xy) - M(p.xy + e.xy), M(p.xy - e.yx) - M(p.xy + e.yx));
    float pit = smoothstep(.72, .85, fbm(p.xy * 7.)); put(h, t, normalize(vec3((vec2(vn(p.xy * 60.), s) - .5) * vec2(.05, .11) - g * .8, 1.)), vec3(.30, .31, .33) * (.55 + .35 * s + .25 * s2) * (1. - .5 * pit), .36 + .25 * pit, .05); h.metal = true; return; }
  // through the slot: walk down its side
  vec3 q = p; for (int i = 0; i < 14; i++) { q += rd * (D / 14.) / -rd.z; if (M(q.xy) < .5) { vec2 e = vec2(.004, 0); vec2 g = vec2(M(q.xy + e.xy) - M(q.xy - e.xy), M(q.xy + e.yx) - M(q.xy - e.yx)); float dp = -q.z / D;
      put(h, t + (p.z - q.z) / -rd.z, normalize(vec3(g + 1e-5, .1)), vec3(0), .5, 0.); h.emi = vec3(1., .74, .44) * P[0] * (.10 + .55 * dp * dp) * (.7 + .5 * vn(q.xy * 60.)); if (length(q.xy - vec2(P[2], P[3])) < .10) h.emi = vec3(1., .04, .012) * P[1] * (.2 + dp); return; } }
  put(h, t + .1, vec3(0, 0, 1), vec3(0), 1., 0.); float un = .65 + .35 * sin(p.x * 1.4 + 1.) + .3 * (vn(p.xy * 3.) - .5); h.emi = vec3(1., .80, .52) * P[0] * 1.35 * un;
  if (length(q.xy - vec2(P[2], P[3])) < .10) h.emi = vec3(1., .05, .015) * P[1] * 2.2; }"""


class Shot:
    """args: up = when the light behind comes on. lamp = where on the frame (0..1) the city left its lamp."""

    def __init__(self, w, h, a):
        self.a, self.w, self.h = a, w, h
        m = typeset.mask(W, H, [("P = NP", "print", 560, 1760, 1210, "mm")])
        self.q = (3035, 1210)
        import cv2
        q = typeset.mask(W, H, [("?", "book", 590, self.q[0], self.q[1] - 4, "mm")])           # the lighter weight has the better hook
        m = np.maximum(m, cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))))
        s = "HARVEST"
        m = np.maximum(m, typeset.mask(W, H, [(c, "print", 104, 2048 + (i - 3) * 190, 1720, "mm") for i, c in enumerate(s)]))
        # find the dot
        sub = m[self.q[1]:self.q[1] + 330, self.q[0] - 200:self.q[0] + 200] > .5
        ys = np.where(sub.any(1))[0]
        gap = np.where(np.diff(ys) > 1)[0]
        y0 = ys[gap[-1] + 1] if len(gap) else ys[0]
        yy, xx = np.where(sub[y0:])
        cx, cy = xx.mean() + self.q[0] - 200, yy.mean() + y0 + self.q[1]
        self.dot = ((cx / W - .5) * 4, (.5 - cy / H) * 2.25)
        self.s = gl.Scene(SRC, w, h, dict(ti=m.astype("f4")))
        self.look = dict(exposure=1.2, bloom=.09, halation=.07, vignette=.5, grain_=.024, lift=(.0005, .0006, .0010))

    def cam(self, t):
        z = 3.62 - .03 * t
        dx, dy = self.dot
        k = 2 * np.tan(np.radians(31) / 2) * z
        fx, fy = self.a.get("lamp", (.66, .54))                     # the lamp does not move on the cut
        x, y = dx - (fx - .5) * k * 16 / 9, dy + (fy - .5) * k
        return dict(pos=np.array([x, y, z]), at=[x, y, 0], fov=31, focus=z, ap=.012)

    def frame(self, t, dt, spp, n):
        up = self.a.get("up", .5)
        b = keys(t, (up + .45, (.42,)), (up + 1.35, (1.,)))[0] * (1 + .03 * np.sin(t * 7) * np.sin(t * 2.3))
        if t < up + .45: b = .42 * np.exp(-max(0, t - up - .07) / .06) * (t >= up)        # an old tube: it catches once, dies, and catches for good
        L = [((-3.4 + .22 * t, 2.2, 1.5), .22, (5.2 * b + .0, 5.6 * b, 6.6 * b), None, -1), ((*self.dot, .20), .02, (.035, .0012, .0004), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, [b, 1., *self.dot], seed=n)
        return gl.lamp(x, self.cam(t), (*self.dot, 0.), .9, core=2.4)
