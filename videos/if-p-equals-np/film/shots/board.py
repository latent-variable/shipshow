"""A schoolroom blackboard: a long addition, half wiped, and window light."""
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift

W, H = 4096, 2304
SRC = """
#define BOUNCES 2
uniform sampler2D ti;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  float t = -ro.z / rd.z, t2; vec3 n; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 uv = vec2(p.x / 4. + .5, .5 - p.y / 2.25); vec3 c = vec3(0); if (abs(uv.x - .5) < .5 && abs(uv.y - .5) < .5) c = texture(ti, uv).rgb;
    put(h, t, normalize(vec3((vn(p.xy * 90.) - .5) * .10, (vn(p.xy * 90. + 7.) - .5) * .10, 1.)), vec3(.022, .030, .027) * (.8 + .4 * fbm(p.xy * 3.)) + c.r * vec3(.74, .73, .69) + c.g * vec3(.10, .11, .105), .62, .03); }
  if (box(ro, rd, vec3(0, -1.20, .05), vec3(2.4, .05, .07), h.t, t2, n)) { vec3 p = ro + rd * t2; put(h, t2, n, vec3(.24, .13, .06) * (.6 + .7 * fbm(p.xz * vec2(3., 40.))) + .25 * step(.5, n.y) * smoothstep(.5, .7, fbm(p.xz * 9.)), .5, .04); }
  if (box(ro, rd, vec3(.52, -1.137, .06), vec3(.09, .012, .012), h.t, t2, n)) put(h, t2, n, vec3(.8), .9, .01);
}"""


def chalk():
    """Sums drawn a stroke at a time: letters broken up by the grain of the slate."""
    r = np.random.default_rng(6)
    im = np.zeros((H, W), "f4")
    rows = [(900, 620, " 4716"), (900, 960, "+2938"), (900, 1400, " 7654"), (2350, 700, "309"), (2200, 1000, "x17")]
    for x, y, s in rows:
        for c in s:
            if c != " ":
                m = typeset.mask(420, 420, [(c, "hand", 300, 210, 210, "mm")])
                M = cv2.getRotationMatrix2D((210, 210), r.normal(0, 4) - 3, 1)
                M[:, 2] += r.normal(0, 7, 2)
                m = cv2.warpAffine(cv2.GaussianBlur(m, (0, 0), 9), M, (420, 420))
                m = np.clip((m - .10) * 3.2, 0, 1)
                a, b = y - 210, int(x) - 210
                im[a:a + 420, b:b + 420] = np.maximum(im[a:a + 420, b:b + 420], m)
            x += 215
    for x0, x1, y in ((820, 2020, 1185), (2130, 2960, 1215)):
        for x in range(x0, x1):
            yy = int(y + 5 * np.sin(x * .011) + (x - x0) * -.012)
            im[yy - 8:yy + 8, x] = np.maximum(im[yy - 8:yy + 8, x], .85)
    g = typeset.noise(H, W, 2.2, 4) * .5 + typeset.noise(H, W, 5, 5) * .5
    d = cv2.resize(r.standard_normal((H // 3, W // 14)).astype("f4"), (W, H)) * .4
    c = np.clip((im - .40 - .30 * g - .16 * d) * 2.6, 0, 1)
    wipe = np.clip(.5 + .5 * np.sin(np.linspace(0, 5, W)[None] * .9 + np.linspace(0, 2, H)[:, None] * 3 + typeset.noise(H, W, 500, 8) * .8), 0, 1)
    sm = cv2.blur(im, (401, 41)) * 1.1 + .35 * np.clip(typeset.noise(H, W, 420, 9) * .5 + .3, 0, 1) * (1 + .35 * cv2.resize(r.standard_normal((H // 4, 8)).astype("f4"), (W, H)))
    return np.stack([c * (.55 + .45 * wipe), np.clip(sm, 0, 1), c * 0], -1)


class Shot:
    def __init__(self, w, h, a):
        self.a = a
        self.s = gl.Scene(SRC, w, h, dict(ti=(chalk() * 255).astype("u1")))
        self.look = dict(exposure=1.35, bloom=.07, halation=.05, vignette=.5, grain_=.034, tint=(1.02, 1., .93), sat=.75)

    def cam(self, t):
        k = t / self.a.get("dur", 3.)
        return dict(pos=np.array([-1.05 + .30 * k, -.52 + .04 * k, 2.05 - .10 * k]) + drift(t, .008, 61), at=[-.05 + .12 * k, .06, 0], fov=44, focus=2.2, ap=.028, roll=-.015)

    def frame(self, t, dt, spp, n):
        L = [((3.6, 1.9, 2.6), .5, (24, 22.5, 19), None, -1), ((-3., 1., 4.), 1., (2.0, 2.3, 2.8), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, seed=n)
        return gl.lamp(x, self.cam(t), (1.62, .72, .05), .9, core=2.6)
