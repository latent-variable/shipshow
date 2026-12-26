"""The sum, on a mechanical register: ten ivory wheels behind a black enamel plate, each carrying the next."""
import numpy as np
from kit import gl, typeset
from kit.look import drift, keys

SRC = """
#define BOUNCES 3
#define SKY(d) vec3(.012, .011, .010) * smoothstep(-.2, .9, d.y)
uniform sampler2D dg, pl, ph;
const float PW = 1.0, RAD = 1.75;
float slotx(int i) { return float(i) * 1.0 + (i > 0 ? .34 : 0.) + (i > 3 ? .34 : 0.) + (i > 6 ? .34 : 0.) - 5.0; }
void scene(vec3 ro, vec3 rd, float tm, inout Hit h) {
  // plate, front face at z=0, windows cut through it
  float t = -ro.z / rd.z; vec3 p = ro + rd * t; bool open = false; vec2 q = vec2(0); float ed = 1.;
  if (t > 1e-4 && t < h.t && abs(p.x) < 14. && abs(p.y) < 8.) {
    for (int i = 0; i < 10; i++) { vec2 d = abs(p.xy - vec2(slotx(i), 0.)) - vec2(.40, .66) + .06; float s = length(max(d, 0.)) + min(max(d.x, d.y), 0.) - .06; ed = min(ed, s); }
    if (ed > 0.) { vec2 uv = vec2(p.x / 20. + .5, .5 - p.y / 10.); float a = texture(pl, uv).r; vec3 n = vec3(0, 0, 1); vec2 e = vec2(1. / 4096., 0);
      vec2 g = vec2(vn(p.xy * 26.) - vn(p.xy * 26. + vec2(.35, 0)), vn(p.xy * 26.) - vn(p.xy * 26. + vec2(0, .35))) * .30;
      float r = smoothstep(.10, .0, ed); vec2 bd = vec2(0); if (r > 0.) { float b0 = 1e9; for (int i = 0; i < 10; i++) { vec2 c = p.xy - vec2(slotx(i), 0.); vec2 d = abs(c) - vec2(.40, .66); float s = max(d.x, d.y); if (s < b0) { b0 = s; bd = d.x > d.y ? vec2(sign(c.x), 0) : vec2(0, sign(c.y)); } } }
      float wear = smoothstep(.55, .8, fbm(p.xy * 3.) + .25 * r);
      put(h, t, normalize(vec3(g * (1. - r) - bd * r * .9, 1.)), vec3(.018, .019, .021), .34, .05);
      if (r > .15) { h.alb = vec3(.70, .52, .28) * (.55 + .5 * vn(p.xy * 40.)); h.metal = true; h.rough = .30; }
      h.alb = mix(h.alb, vec3(.72, .66, .52), a * (1. - .5 * wear)); if (a > .4) { h.metal = false; h.rough = .6; }
    } }
  // wheels: axis along x, y = 0, z = -RAD - .16
  vec3 o = ro - vec3(0, 0, -RAD - .16); float A = dot(rd.yz, rd.yz), B = dot(o.yz, rd.yz), C = dot(o.yz, o.yz) - RAD * RAD, D = B * B - A * C;
  if (D > 0.) { t = (-B - sqrt(D)) / A; if (t > 1e-4 && t < h.t) { p = o + rd * t; for (int i = 0; i < 10; i++) { float x = p.x - slotx(i); if (abs(x) < .46) {
      float an = atan(p.y, p.z) / (2. * PI) * 10.; float v = P[i] - an; float k = floor(v + .5), f = v - k; vec2 uv = vec2((mod(k, 10.) + clamp(x / 1.0 + .5, 0., 1.)) / 10., .5 + f * .92);
      float a = texture(dg, uv).r; vec3 n = normalize(vec3(0, p.y, p.z)); n.x += .25 * smoothstep(.40, .46, abs(x)) * sign(x) ; float w = fbm(vec2(x * 3. + float(i) * 9., v * 2.));
      float sc = smoothstep(.93, 1., vn(vec2(x * 90., k * 3. + f * 5.)));
      put(h, t, normalize(n), mix(vec3(.66, .59, .44) * (.72 + .45 * w) - .1 * sc, vec3(.022), a * smoothstep(.10, .35, w + .15)), .33, .045); break; } } } }
  t = (-RAD - 1. - ro.z) / rd.z; if (t > 1e-4 && t < h.t) put(h, t, vec3(0, 0, 1), vec3(.01), .8, .02);
}"""


def digits():
    return typeset.mask(5120, 512, [(str(i), "wheel", 430, i * 512 + 256, 262, "mm") for i in range(10)])


def plate():
    s = 4096 / 20
    X = lambda x: (x + 10) * s
    it = [("$", "wheel", 210, X(-6.05), 2048 / 2, "mm")] + [(",", "wheel", 230, X(x), 1024 + 95, "mm") for x in (-4.33, -.99, 2.35)]
    return typeset.ink(typeset.mask(4096, 2048, it), 4, .3, 1.5)


class Shot:
    """args: run = seconds it takes, to = final value (whole dollars)."""

    def __init__(self, w, h, a):
        self.a = a
        self.s = gl.Scene(SRC, w, h, dict(dg=(digits() * 255).astype("u1"), pl=(plate() * 255).astype("u1")))
        self.look = dict(exposure=1.35, bloom=.07, halation=.07, vignette=.55, grain_=.024, tint=(1.03, 1., .95))
        to, T = a["to"], a["run"]
        # each wheel turns by its own share, from units (a blur) to billions (four deliberate clicks)
        self.T, self.to = T, to

    def wheels(self, t):
        """Position of each wheel, billions first: a true count, each wheel carried by the last tenth of the one below."""
        u = np.clip(t / self.T, 0, 1)
        v = self.to * (1 - (1 - u) ** 2.2) if u < 1 else float(self.to)
        out = []
        for k in range(9, -1, -1):
            x = v / 10 ** k
            b = np.floor(x)
            f = x - b
            out.append(b + (np.clip((f - .86) / .14, 0, 1) ** 2 if k else f))
        # settle: the heavy wheels rock once as they catch
        s = t - self.T
        if s > 0:
            out = [o + .035 * np.exp(-s * 9) * np.sin(s * 34) * (i < 2) for i, o in enumerate(out)]
        return out

    def cam(self, t):
        k = np.clip(t / self.a.get("dur", 5.), 0, 1)
        x = keys(k, (0, (-3.4,)), (.45, (-.9,)), (1, (-0.15,)))[0]
        z = keys(k, (0, (4.2,)), (.45, (9.6,)), (1, (10.3,)))[0]
        return dict(pos=np.array([x - 1.6, -1.25, z]) + drift(t, .02, 8), at=[x + .1, .10, -.1], fov=42, focus=float(np.hypot(z, 1.6) - .05), ap=.10, roll=.02)

    def frame(self, t, dt, spp, n):
        L = [((-8.5, 5.2, 6.4), .55, (250, 200, 134), None, -1), ((9, -3, 6), 1.6, (14, 18, 28), None, -1), ((6.55, 1.30, .10), .03, (.55, .02, .007), None, -1)]
        base = [10 * np.floor(v / 10) for v in self.wheels(t)]      # keep the numbers small enough for the shader
        P = lambda u: [v - b for v, b in zip(self.wheels(u), base)]
        x = self.s.render(self.cam, t, dt, spp, L, P, seed=n)
        return gl.lamp(x, self.cam(t), (6.55, 1.30, .02), 1., core=3.4)
