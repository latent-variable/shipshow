"""Every message of ten letters, chalked on a wall that does not end, and one small person in front of it. args: dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift
from kit.riso import Layer
from shots.desk import MANY

SRC = """
#define BOUNCES 2
uniform sampler2D wl, mn;
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t = -ro.z / rd.z;
  if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; float b = fbm(p.xy * 1.1), c = fbm(p.xy * vec2(9., 7.)); vec3 al = vec3(.23, .085, .048) * (.45 + .9 * b) * (.7 + .5 * c); vec2 u = vec2(p.x / 9. + .5, 1. - fract(p.y / 9.) ); float k = textureLod(wl, u, max(0., log2(t * .42))).r;
    vec2 g = p.xy / vec2(1.5, .9); vec2 e = abs(fract(g) - .5); float j = smoothstep(.485, .496, max(e.x, e.y)); al = mix(al, vec3(.78, .74, .66), k * (.55 + .5 * c)); put(h, t, normalize(vec3((c - .5) * .25, (vn(p.xy * 30.) - .5) * .2, 1.)), al * (1. - .75 * j), .9, .01); }
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; put(h, t, vec3(0, 1, 0), vec3(.05, .04, .04) * (.6 + .8 * fbm(p.xz * 2.)), .30, .04); }
  t = (1.25 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { vec3 p = ro + rd * t; vec2 u = vec2((p.x - 1.15) / 1.8 + .5, 1. - p.y / 1.8); if (u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1. && textureLod(mn, u, 0.).r > .5) put(h, t, vec3(0, 0, 1), vec3(.012), .9, .0); }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; r = np.random.default_rng(6); L = Layer(3600, 3600); k = 0
        for j in range(20):
            for i in range(4): L.text(MANY[(k * 5 + j) % len(MANY)], "hand", 38, 135 + i * 270 + r.normal(0, 5), 27 + j * 54 + r.normal(0, 2), "mm", r.normal(0, 1)); k += 1
        g = Layer(1024, 1024); g.disc(540, 92, 48, ry=60).rect(518, 130, 46, 60).poly([(470, 175), (610, 175), (662, 250), (668, 560), (640, 780), (452, 780), (420, 560), (424, 250)]).poly([(470, 770), (536, 770), (530, 1060), (478, 1060)]).poly([(556, 770), (624, 770), (618, 1060), (562, 1060)]).poly([(424, 260), (470, 240), (400, 520), (330, 640), (300, 610), (372, 500)]).rect(262, 600, 60, 90, 8)
        self.s = gl.Scene(SRC, w, h, dict(wl=(typeset.ink(L.f(), 5, .55, 1.0, 2.) * 255).astype("u1"), mn=g.a)); self.look = dict(exposure=1.5, vignette=.55, grain_=.030, halation=.06, tint=(1.03, 1., .95))

    def cam(self, t):
        k = t / self.a["dur"]; k = k * k * (3 - 2 * k); p = np.array([-.5, 1.15 + .5 * k, 7.0 + 4.6 * k]) + drift(t, .008, 8); return dict(pos=p, at=[.15 + .1 * k, 2.1 + 1.75 * k, 0], fov=50, focus=6.0 + 4.6 * k, ap=.02, roll=.03)

    def frame(self, t, dt, spp, n):
        f = 1 + .05 * np.sin(t * 9) + .04 * np.sin(t * 23); x = self.s.render(self.cam, t, dt, spp, [((.70, .72, .85), .05, (3.6 * f, 2.0 * f, .85 * f), None, -1), ((-5, 11, 7), 1.2, (105, 104, 104), None, -1)], seed=n)
        x = gl.lamp(x, dict(self.cam(t), ap=0), (.70, .72, .85), .35, (1., .55, .2), 2.2, .8); return gl.lamp_at(x, self.cam(t), *self.a.get("lamp", (.08, .8)), 0, .8 + .2 * np.cos(2.6 * t))
