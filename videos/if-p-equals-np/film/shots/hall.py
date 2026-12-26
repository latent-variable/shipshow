"""The mining hall: a wall of machines, fans, nobody. Inked: the picture is rendered, then forced to a few hard tones."""
import cv2
import numpy as np
from kit import gl
from kit.look import blur, drift, finish

SRC = """
#define BOUNCES 3
const vec2 C = vec2(.62, .46);
void wall(vec3 ro, vec3 rd, float X, float sd, float tm, inout Hit h) {
  float t = (X - ro.x) / rd.x; if (t < 1e-4 || t >= h.t) return; vec3 p = ro + rd * t; if (p.y < 0. || p.y > 4.6) return;
  vec2 u = vec2(p.z, p.y - .10); vec2 id = floor(u / C); vec2 q = (u / C - id - .5) * C; vec3 n = vec3(-sd, 0, 0); float sh = abs(q.y) - .205; // shelf
  put(h, t, n, vec3(.10), .5, .05);
  if (sh > 0.) { h.alb = vec3(.16); h.n = normalize(vec3(-sd, .5, 0)); return; }
  float bx = abs(q.x) - .285; if (bx > 0.) { h.alb = vec3(.004); return; }
  float edge = smoothstep(-.02, 0., max(bx, abs(q.y) - .185)); if (abs(q.y) > .19) { h.alb = vec3(.004); return; }
  h.n = normalize(vec3(-sd, sign(q.y) * edge, sign(q.x) * edge)); h.alb = vec3(.22, .23, .25);
  for (int s = -1; s < 2; s += 2) { vec2 c = q - vec2(float(s) * .138, .02); float r = length(c); if (r < .128) { float a = atan(c.y, c.x) + tm * (17. + 5. * h1(id + float(s))) * (1. - P[0]) ; float bl = smoothstep(.1, .5, sin(a * 7. + r * 26.)); h.alb = vec3(.012 + .075 * bl * smoothstep(.03, .05, r)); h.rough = .4;
      if (r < .036) h.alb = vec3(.20); float ring = abs(fract(r * 26.) - .5); if (ring < .10) h.alb = vec3(.34); if (r > .118) h.alb = vec3(.40); if (abs(c.x) < .004 || abs(c.y) < .004) h.alb = vec3(.34); } }
  vec2 l = q - vec2(.0, -.155); if (length(l) < .011) { float on = step(P[1], h1(id * 1.3 + sd * 9.)) * step(.18, fract(tm * (1.2 + 2. * h1(id)) + h1(id + 3.))); h.emi = vec3(.75, .9, 1.) * 9. * on; } }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  wall(ro, rd, -1.55, -1., tm, h); wall(ro, rd, 1.55, 1., tm, h); float t; vec3 n, p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, normalize(vec3((vn(p.xz * 14.) - .5) * .05, 1., (vn(p.xz * 14. + 3.) - .5) * .05)), vec3(.05), .12 + .22 * smoothstep(.4, .6, fbm(p.xz * 1.4)), .06); }
  t = (4.6 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, -1, 0), vec3(.03), .8, .02); }
  if (abs(ro.z + rd.z * h.t) < 60.) for (int i = 0; i < 2; i++) { float x = i == 0 ? -.75 : .75; if (box(ro, rd, vec3(x, 4.25, -15.), vec3(.14, .05, 22.), h.t, t, n)) put(h, t, n, vec3(.25), .5, .04); }  // cable trays
  t = (-26. - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; put(h, t, vec3(0, 0, 1), vec3(.02), .8, .02); }
}"""


def ink(x, n):
    """Noir ink: black, one deep blue, one pale, with dry-brush edges between them. The red lamp is left alone."""
    h, w = x.shape[:2]
    s = h / 1080
    l = x @ np.array([.3, .5, .2], "f4")
    l = cv2.bilateralFilter(np.log1p(l * 40).astype("f4"), 0, .35, 2.2 * s)
    r = np.random.default_rng(n // 3)                           # the brush is redrawn on threes, like cel animation
    j = cv2.resize(r.standard_normal((h // 3, max(2, w // 26))).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC) * .16 + cv2.resize(r.standard_normal((h // 5, w // 5)).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC) * .07
    v = l + j * (.35 + .4 * l)
    st = lambda a, e=.05: np.clip((v - a + e) / (2 * e), 0, 1)[..., None]
    o = np.array([.004, .005, .010], "f4") + st(.50) * np.array([.014, .034, .085], "f4") + st(1.25) * np.array([.05, .13, .24], "f4") + st(2.2) * np.array([.55, .62, .60], "f4")
    return o.astype("f4")


class Shot:
    """args: cam 'aisle' | 'wall'; dead = share of the machines already dark (0..1), and `out` = (t0, t1) to let them all go."""

    def __init__(self, w, h, a):
        self.a = a
        self.s = gl.Scene(SRC, w, h)
        self.look = dict(exposure=1.15, bloom=.05, halation=.05, vignette=.25, grain_=.016, sat=1.05)

    def cam(self, t):
        k = t / self.a.get("dur", 3.5)
        if self.a.get("cam") == "wall":
            return dict(pos=np.array([-.95 + .10 * k, 1.05 + .10 * k, -1.4 - .8 * k]) + drift(t, .008, 52), at=[1.5, 1.55, -4.0 - .8 * k], fov=50, focus=3., ap=.004)
        return dict(pos=np.array([-.55, .75 + .06 * k, 1.8 - 1.5 * k]) + drift(t, .008, 51), at=[.10, 2.0, -9.], fov=58, focus=6., ap=.004)

    def frame(self, t, dt, spp, n):
        a = self.a
        o = a.get("out")
        dead = np.clip((t - o[0]) / (o[1] - o[0]), 0, 1) if o else a.get("dead", 0.)
        g = 1 - .82 * dead
        L = [((.9, 4.0, -24.), .5, (62 * g, 66 * g, 70 * g), None, -1), ((-1.2, 4.2, -9.), .10, (17 * g, 18 * g, 20 * g), (.5, -1., -.15), .55), ((1.1, 4.2, -3.6), .10, (13 * g, 14 * g, 15 * g), (-.6, -1., -.1), .55)]
        x = self.s.render(self.cam, t, dt, spp, L, [dead * .9, dead * 1.01], seed=n)
        q = (1.42, 1.98, -5.35) if a.get("cam") == "wall" else (-.05, 3.95, -16.)
        return gl.lamp(ink(x, n), self.cam(t), q, 1.2, core=2.6)
