"""A real photograph or poster, as a thing in a room: a print on a desk under a lamp, or a sheet pasted to a wall."""
import os
import cv2
import numpy as np
from kit import gl, typeset
from kit.look import drift

SRC = """
#define BOUNCES 2
uniform sampler2D ti;
float Hf(vec2 p) { vec2 q = p / vec2(P[0], P[1]); return P[2] * (pow(abs(q.x), 3.) * .10 + pow(abs(q.x * q.y), 2.) * .16 + .018 * sin(q.y * 5. + q.x * 2.)) + P[3] * (.010 * fbm(p * 5.) + .004 * smoothstep(.010, .0, abs(q.y - .02)) + .004 * smoothstep(.012, .0, abs(q.x + .01))); }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {     // the print faces +z
  float t = ro.z > .4 ? max(.001, (.4 - ro.z) / rd.z) : .001, lt = t; if (rd.z > 0.) t = .008; bool ok = false; vec3 p;
  for (int i = 0; i < 70 && t < min(h.t, 20.); i++) { p = ro + rd * t; if (p.z > .5 && rd.z > 0.) break; float d = p.z - Hf(p.xy); if (d < (rd.z > 0. ? -.0005 : .0002)) { ok = true; break; } t += max(d * .6, .0005); }
  vec2 q = p.xy / vec2(P[0], P[1]);
  if (ok && abs(q.x) < 1. && abs(q.y) < 1.) { vec2 uv = vec2(q.x * .5 + .5, .5 - q.y * .5); vec3 c = pow(texture(ti, uv).rgb, vec3(2.2)); vec2 e = vec2(.004, 0); vec3 n = normalize(vec3(Hf(p.xy - e.xy) - Hf(p.xy + e.xy), Hf(p.xy - e.yx) - Hf(p.xy + e.yx), .008));
    put(h, t, n, c * .86, P[4], P[5]); return; }
  t = (-.02 - ro.z) / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; vec3 al; vec3 n = vec3(0, 0, 1);
    if (P[6] < .5) { float g = fbm(vec2(p.x * 1.2, p.y * 16.)); al = vec3(.085, .046, .024) * (.6 + .9 * g); put(h, t, n, al, .32, .045); }
    else { vec2 b = vec2(p.x * 1.6 + .5 * mod(floor(p.y * 4.6), 2.), p.y * 4.6); vec2 f = fract(b); float m = smoothstep(.0, .035, f.x) * smoothstep(1., .965, f.x) * smoothstep(0., .09, f.y) * smoothstep(1., .91, f.y); float r = h1(floor(b)); n = normalize(vec3((f.x - .5) * (1. - m) * 1.2 + (vn(p.xy * 50.) - .5) * .2, (f.y - .5) * (1. - m) * 1.2 + (vn(p.xy * 50. + 5.) - .5) * .2, 1.));
      put(h, t, n, mix(vec3(.20, .19, .17), vec3(.20, .085, .055) * (.5 + .8 * r), m) * (.6 + .7 * fbm(p.xy * 5.)), .85, .01); } } }"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a
        p = os.path.expandvars(a["still"])
        im = cv2.imread(p)[..., ::-1].astype("f4") / 255
        if a.get("crop"):
            H, W = im.shape[:2]; x0, y0, x1, y1 = a["crop"]
            im = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
        k = 1800 / max(im.shape[:2])
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        self.table = a["cam"] == "table"
        if self.table:                                     # white border, a warm silver print
            g = im @ np.array([.3, .59, .11], "f4")
            im = np.stack([g, g * .965, g * .89], -1) * .94 + .02
            im = cv2.copyMakeBorder(im, 70, 90, 70, 70, cv2.BORDER_CONSTANT, value=(.88, .85, .77))
        H, W = im.shape[:2]
        n = typeset.noise(H, W, 2.2, 3)[..., None] * .010 + typeset.noise(H, W, 200, 4)[..., None] * .018
        self.half = (W / H, 1.)
        self.s = gl.Scene(SRC, w, h, dict(ti=(np.clip(im + n, 0, 1) * 255).astype("u1")))
        self.look = dict(exposure=1.3, bloom=.06, halation=.05, vignette=.55, grain_=.032, tint=(1.03, 1., .93))

    def cam(self, t):
        k = t / self.a.get("dur", 3.)
        if self.table and self.a.get('side') == 'right':      # from the other side, closer: the typist, the windows
            return dict(pos=np.array([-.42 + .16 * k, -.62 + .06 * k, 1.30 - .10 * k]) + drift(t, .007, 83), at=[.02 + .05 * k, .02, 0], fov=46, focus=1.45, ap=.014, roll=-.04)
        if self.table:
            return dict(pos=np.array([.40 - .30 * k, -.86 + .10 * k, 1.62 - .20 * k]) + drift(t, .007, 81), at=[-.16 + .16 * k, .26 - .04 * k, 0], fov=46, focus=1.90 - .12 * k, ap=.014, roll=.03)
        return dict(pos=np.array([-1.05 + .26 * k, -.42 + .05 * k, 2.10 - .22 * k]) + drift(t, .008, 82), at=[.10, .14, 0], fov=48, focus=2.35 - .2 * k, ap=.020, roll=-.02)

    def frame(self, t, dt, spp, n):
        if self.table:
            L, p, q = [((-1.9, 1.5, 1.25), .14, (19, 16, 11), None, -1), ((3, -2, 4), 1., (.7, .9, 1.4), None, -1)], [*self.half, 1., .25, .24, .045, 0], (-1.62, .92, .03) if self.a.get('side') != 'right' else (-.98, .84, .06)
        else:
            sw = .5 + .5 * np.sin(t * 1.1 - .9)                # headlamps going by
            L, p, q = [((-2.6, 2.3, 1.9), .20, (19, 17, 13), None, -1), ((-5 + 7 * sw, -.6, 5.), .3, (6, 5.4, 4.2), None, -1)], [*self.half, .25, 1.6, .62, .025, 1], (1.28, .92, .05)
        x = self.s.render(self.cam, t, dt, spp, L, p, seed=n)
        if self.a.get('lamp_at'):
            return gl.lamp_at(x, self.cam(t), *self.a['lamp_at'], core=2.4)
        return gl.lamp(x, self.cam(t), q, 1., core=2.4)
