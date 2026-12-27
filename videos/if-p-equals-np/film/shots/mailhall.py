"""A long hall, a front door, a letterbox. The flap is still; there is nothing on the mat. args: dur, lamp"""
import numpy as np
from kit import gl
from kit.look import drift, ease

SRC = """
#define BOUNCES 3
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) { float t; vec3 n; vec3 p;
  t = -ro.y / rd.y; if (t > 1e-4 && t < h.t) { p = ro + rd * t; float row = floor(p.x / .14); float z = p.z + h1(row) * 3.; float b = floor(z / 1.1); vec2 e = vec2(fract(p.x / .14), fract(z / 1.1)); vec3 al = vec3(.13, .060, .026) * (.55 + .8 * h1(vec2(row, b))) * (.7 + .6 * vn(vec2(p.x * 90., p.z * 4.))); if (min(e.x, 1. - e.x) < .03 || min(e.y, 1. - e.y) < .004) al *= .25; put(h, t, normalize(vec3((h1(vec2(row, b)) - .5) * .02, 1, (vn(p.xz * 5.) - .5) * .02)), al, .20, .05); }
  t = (2.9 - ro.y) / rd.y; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, -1, 0), vec3(.35, .33, .30), .9, 0.);
  for (int s = -1; s < 2; s += 2) { float X = 1.0 * float(s); t = (X - ro.x) / rd.x; if (t > 1e-4 && t < h.t) { p = ro + rd * t; vec3 al = p.y < .95 ? vec3(.20, .17, .13) : vec3(.21, .15, .16) * (.85 + .3 * smoothstep(.3, .7, vn(p.zy * vec2(9., 6.)) * .6 + .4 * (.5 + .5 * sin(p.z * 26.) * sin(p.y * 17.)))); vec3 N = vec3(-float(s), 0, 0); if (abs(p.y - .97) < .03) { al = vec3(.09, .05, .03); } if (p.y < .95) { vec2 q = abs(vec2(fract(p.z / .8) - .5, (p.y - .52) / .8)); float m = max(q.x, q.y); if (abs(m - .38) < .018) al *= .35; } if (p.y < .14) al = vec3(.08, .05, .03); put(h, t, N, al, .6, .02); } }
  t = -ro.z / rd.z; if (t > 1e-4 && t < h.t) { p = ro + rd * t; bool door = abs(p.x) < .52 && p.y < 2.2 && p.y > .012; if (!door) { bool fan = p.y > 2.30 && p.y < 2.70 && abs(p.x) < .50; bool gap = p.y <= .012 && abs(p.x) < .52; float bar = min(abs(p.x), abs(abs(p.x) - .25)); if (gap) { put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = vec3(.75, .88, 1.) * 2.5; } else if (fan && bar > .010) { put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = vec3(.62, .80, 1.) * 1.5 * (.7 + .4 * p.y / 2.7); } else put(h, t, vec3(0, 0, 1), abs(p.x) < .62 && p.y < 2.8 ? vec3(.10, .06, .035) : vec3(.20, .15, .15), .6, .02); }
    else { vec2 q = vec2(abs(p.x), p.y); vec3 al = vec3(.030, .055, .048); vec3 N = vec3(0, 0, 1); vec2 c = vec2(abs(q.x - .25), abs(q.y - (q.y > 1.12 ? 1.66 : .54))); vec2 b = vec2(.17, q.y > 1.12 ? .40 : .36); vec2 d = abs(c - b); if (c.x < b.x + .015 && c.y < b.y + .015 && min(d.x, d.y) < .015) al *= .3; put(h, t, N, al * (.85 + .3 * vn(p.xy * vec2(60., 5.))), .28, .05); 
      vec2 s = vec2(abs(p.x), abs(p.y - 1.10)); if (s.x < .165 && s.y < .050) { put(h, t, N, vec3(.62, .45, .20), .25, .05); h.metal = true; if (s.x < .130 && s.y < .021) { float open = P[0]; put(h, t, vec3(0, 0, 1), vec3(0), 1., 0.); h.emi = vec3(.80, .92, 1.) * 2.6; } }
      if (length(p.xy - vec2(.43, 1.10)) < .035) { put(h, t, N, vec3(.62, .45, .20), .25, .05); h.metal = true; } } }
  if (box(ro, rd, vec3(0, .008, .62), vec3(.42, .010, .27), h.t, t, n)) { p = ro + rd * t; put(h, t, normalize(vec3(vn(p.xz * 160.) - .5, 1.2, vn(p.xz * 160. + 4.) - .5)), vec3(.15, .095, .045) * (.5 + .9 * vn(p.xz * 130.)) * (max(abs(p.x) / .42, abs(p.z - .62) / .27) > .90 ? .35 : 1.), .95, .0); }
  { vec3 c = vec3(-.86, .78, 3.0); if (box(ro, rd, c, vec3(.14, .018, .45), h.t, t, n)) put(h, t, n, vec3(.09, .04, .02), .25, .05); for (int k = -1; k < 2; k += 2) if (box(ro, rd, vec3(-.76, .39, 3.0 + .40 * float(k)), vec3(.018, .39, .018), h.t, t, n)) put(h, t, n, vec3(.09, .04, .02), .3, .05); }
}"""


class Shot:
    def __init__(self, w, h, a):
        self.a = a; self.s = gl.Scene(SRC, w, h); self.look = dict(exposure=1.7, vignette=.45, grain_=.032, bloom=.20, halation=.05, tint=(.97, 1., 1.04))

    def cam(self, t):
        k = float(ease(t / self.a["dur"] * .9 + .05)); return dict(pos=np.array([.12 - .10 * k, .34 + .10 * k, 7.6 - 3.1 * k]) + drift(t, .006, 5), at=[0, .98 - .06 * k, 0], fov=34, focus=7 - 3 * k, ap=.012, roll=0)

    def frame(self, t, dt, spp, n):
        L = [((0, 2.35, .75), .32, (4.6, 6.0, 7.6), (0, -.62, 1.), .10), ((0, 1.10, .45), .10, (.34, .42, .50), None, -1), ((0, 2.3, 1.6), .3, (.7, .9, 1.15), None, -1), ((.3, 2.6, 8.5), .3, (1.3, .8, .45), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, p=[0], seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.).astype("f4")
