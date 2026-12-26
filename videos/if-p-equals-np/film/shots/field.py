"""A hundred and twenty-seven thousand lights, one for each bitcoin: 508 x 250 = 127,000, counted. Then a swath is cut."""
import cv2
import moderngl
import numpy as np
from kit import gl
from kit.look import drift, ease, keys

V = """#version 410
in vec4 a; uniform mat4 M; uniform vec4 q; uniform vec2 R; uniform float tm, cut; out vec3 col; out float hot;
void main() { vec3 p = a.xyz; float g = cut - a.w; float up = 0.;
  if (g > 0.) { up = g; p.y += .55 * g * (1. - exp(-g * 3.)); p.x += 9. * g * g * g; p.z -= 1.5 * g * g; }
  vec4 c = M * vec4(p, 1); gl_Position = c; float z = c.w; float coc = q.x * q.y * abs(1. / q.z - 1. / z);
  float s = max(1.5 * R.y / 1080., 2. * coc + .012 * q.x / z); gl_PointSize = min(s, 220.);
  float tw = .75 + .25 * sin(tm * 1.7 + a.x * 91. + a.z * 57.); float e = .0085 * q.x * q.x / (z * z) / (s * s) * tw; e = min(e * 2.6, 2.4);
  e *= exp(-z * .125) * exp(-up * 1.1); col = mix(vec3(1., .80, .50), vec3(1., .90, .72), fract(a.x * 37.7 + a.z * 11.3)) * e; hot = s; }"""
F = """#version 410
in vec3 col; in float hot; out vec4 O; void main() { float d = length(gl_PointCoord - .5) * 2.; float e = 2.2 / hot; float k = smoothstep(1. + e, 1. - e, d); O = vec4(col * k * (1. + .5 * smoothstep(.6, 1., d) * step(8., hot)), 1); }"""


class Shot:
    def __init__(self, w, h, a):
        self.a, self.w, self.h = a, w, h
        c = gl.ctx()
        r = np.random.default_rng(1)
        x, z = np.meshgrid((np.arange(508) - 253.5) * .155, -np.arange(250) * .20)
        P = np.stack([x + r.normal(0, .016, x.shape), .10 * np.sin(x * .21) * np.cos(z * .17) + .02 * r.random(x.shape), z + r.normal(0, .02, z.shape)], -1).reshape(-1, 3)
        assert len(P) == 127000
        order = np.clip((P[:, 0] + 16) / 32, 0, 1.3) * 1.5 - P[:, 2] / 50 * .7 + .10 * np.sin(P[:, 2] * .9) + r.random(len(P)) * .12      # when each is taken
        d = np.concatenate([P, order[:, None]], 1).astype("f4")
        self.prog = c.program(vertex_shader=V, fragment_shader=F)
        self.vao = c.vertex_array(self.prog, [(c.buffer(d.tobytes()), "4f", "a")])
        self.tex = c.texture((w, h), 4, dtype="f4")
        self.fbo = c.framebuffer([self.tex])
        self.look = dict(exposure=1.2, bloom=.12, halation=.06, vignette=.5, grain_=.026, lift=(.0010, .0011, .0016))

    def cam(self, t):
        k = t / self.a.get("dur", 6.)
        return dict(pos=np.array([-3.4 + 3.2 * k, 1.75 + 1.1 * k, 2.2 - 3.4 * k]) + drift(t, .02, 12), at=[.4 + 1.2 * k, -1.0 + 1.1 * k + 3.7 * (1 - ease((t - .15) / 2.4)), -9.], fov=46, focus=5.2 + 2. * k, ap=.030, roll=.0)

    def frame(self, t, dt, spp, n):
        c, cam = gl.ctx(), self.cam(t)
        out = 0
        N = 16
        for i in range(N):
            u = t + dt * .5 * i / N
            cam = self.cam(u)
            ro, at = np.array(cam["pos"]), np.array(cam["at"])
            f = at - ro; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); up = np.cross(r, f)
            k = 1 / np.tan(np.radians(cam["fov"]) / 2)
            V4 = np.eye(4); V4[0, :3], V4[1, :3], V4[2, :3] = r, up, -f; V4[:3, 3] = -V4[:3, :3] @ ro
            Pm = np.array([[k * self.h / self.w, 0, 0, 0], [0, k, 0, 0], [0, 0, -1.0001, -.01], [0, 0, -1, 0]])
            p = self.prog
            p["M"].write((Pm @ V4).T.astype("f4").tobytes()); p["q"].value = (k * self.h / 2, cam["ap"], cam["focus"], 0); p["R"].value = (self.w, self.h)
            p["tm"].value = u; p["cut"].value = float(max(0, u - self.a.get("cut", 99)) * (2.75 / (self.a["gone"] - self.a["cut"]) if "gone" in self.a else self.a.get("rate", 1.15)))
            self.fbo.use(); self.fbo.clear(); c.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); c.blend_func = moderngl.ONE, moderngl.ONE
            self.vao.render(moderngl.POINTS); c.finish()
            out = out + np.frombuffer(self.tex.read(), "f4").reshape(self.h, self.w, 4)[::-1, :, :3] / N
        c.disable(moderngl.BLEND)
        x = out + .00035 * np.array([1., .9, .8], "f4")
        return gl.lamp(x.astype("f4"), self.cam(t), (6.2, 2.6, -46), 1.1)
