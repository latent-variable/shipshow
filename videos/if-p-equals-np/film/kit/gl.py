"""A small path tracer: one fragment shader per shot, thin lens, motion blur, area lights. Linear light out."""
import os
import cv2
import moderngl
import numpy as np

cv2.setNumThreads(2)                                            # a shared machine

HERE = os.path.dirname(os.path.abspath(__file__))
VERT = "#version 410\nin vec2 v; void main(){gl_Position=vec4(v,0,1);}"
COMMON = open(os.path.join(HERE, "common.glsl")).read()
_ctx = None


def ctx():
    global _ctx
    _ctx = _ctx or moderngl.create_standalone_context(require=410)
    return _ctx


class Scene:
    """`src` defines void scene(ro, rd, time, inout Hit h). Everything that moves is a function of time, given by the shot."""

    def __init__(self, src, w, h, tex=None):
        c = ctx()
        self.w, self.h = w, h
        self.prog = c.program(vertex_shader=VERT, fragment_shader=COMMON.replace("//SCENE//", src))
        self.vao = c.vertex_array(self.prog, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "v")])
        self.acc = c.texture((w, h), 4, dtype="f4")
        self.fbo = c.framebuffer([self.acc])
        self.tex = {}
        for k, a in (tex or {}).items():
            self.set_tex(k, a)

    def set_tex(self, name, a, nearest=False):
        a = np.ascontiguousarray(a if a.ndim == 3 else a[..., None])
        t = self.tex.get(name)
        if t is None or t.size != (a.shape[1], a.shape[0]):
            t = ctx().texture((a.shape[1], a.shape[0]), a.shape[2], dtype="f1" if a.dtype == np.uint8 else "f4", alignment=1)
            self.tex[name] = t
        t.write(a.tobytes())
        if nearest:
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
        else:
            t.build_mipmaps()
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            t.anisotropy = 16.0

    def u(self, k, v):
        if k in self.prog:
            n = self.prog[k].array_length
            self.prog[k].value = v[:n] if n > 1 else v

    def render(self, cam, t, dt, spp, lights=(), p=None, seed=0):
        """cam(t) -> dict(pos, at, fov, focus, ap, roll). lights: (pos, radius, rgb, aim or None, cone cosine)."""
        c = ctx()
        a, b = cam(t), cam(t + dt * .5)
        for i, k in ((0, a), (1, b)):
            self.u(f"cpos{i}", tuple(k["pos"])); self.u(f"cat{i}", tuple(k["at"]))
            self.u(f"cq{i}", (k["fov"], k.get("focus") or float(np.linalg.norm(np.subtract(k["at"], k["pos"]))), k.get("ap", 0), k.get("roll", 0)))
        self.u("tt", (t, t + dt * .5)); self.u("R", (self.w, self.h)); self.u("NL", len(lights))
        L = list(lights) + [((0, 0, 0), 1, (0, 0, 0), None, -1)] * (6 - len(lights))
        self.u("Lp", [(*map(float, l[0]), float(l[1])) for l in L]); self.u("Lc", [tuple(map(float, l[2])) for l in L])
        self.u("Ld", [(*map(float, l[3] or (0, -1, 0)), float(l[4]) if l[3] else -2.) for l in L])
        q = list(p(t) if callable(p) else p or []); q1 = list(p(t + dt * .5) if callable(p) else q)
        q += [0.] * (16 - len(q)); q1 += [0.] * (16 - len(q1))
        self.u("P0", tuple(map(float, q))); self.u("P1", tuple(map(float, q1)))
        for i, (k, x) in enumerate(self.tex.items()):
            x.use(i); self.u(k, i)
        self.fbo.use(); self.fbo.clear()
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
        n = max(1, round(spp / 8))
        for i in range(n):
            self.u("pass_", i); self.u("npass", n); self.u("seed", seed); self.vao.render(); c.finish()
        c.disable(moderngl.BLEND)
        return np.frombuffer(self.acc.read(), "f4").reshape(self.h, self.w, 4)[::-1, :, :3] / (n * 8)


def project(cam, pos, w, h):
    """Pixel place, distance along the lens axis, and blur radius in pixels."""
    ro, at = np.asarray(cam["pos"], float), np.asarray(cam["at"], float)
    f = at - ro; f /= np.linalg.norm(f)
    q = cam.get("roll", 0)
    r = np.cross(f, [np.sin(q), np.cos(q), 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.asarray(pos, float) - ro
    z = d @ f
    k = h / (2 * np.tan(np.radians(cam["fov"]) / 2))
    foc = cam.get("focus") or np.linalg.norm(at - ro)
    return w / 2 + k * (d @ r) / z, h / 2 - k * (d @ u) / z, z, k * cam.get("ap", 0) * abs(1 / foc - 1 / z)


def lamp(img, cam, pos, power=1., rgb=(1., .040, .012), core=1.6, glow=1.):
    """The red lamp, drawn without noise: a point, its blur disc if the lens is focused elsewhere, and the glare round it.
    It is a pinpoint in every scene. Nothing here can make it a glowing screen."""
    h, w = img.shape[:2]
    x, y, z, coc = project(cam, pos, w, h)
    if z <= 0 or not (-200 < x < w + 200 and -200 < y < h + 200):
        return img
    s = h / 1080
    R = max(core * s, coc)
    c = np.array(rgb, "f4")
    q = 6                                                       # the glare is soft: work it out small
    yy, xx = np.mgrid[0:h // q + 1, 0:w // q + 1].astype("f4") * q
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    g = power * glow * .030 / (1 + (d / (60 * s)) ** 2) ** 1.4
    out = img + cv2.warpAffine(g, np.float32([[q, 0, 0], [0, q, 0]]), (w, h), flags=cv2.INTER_LINEAR)[..., None] * c * np.array([1, 1, 1.2], "f4")
    b = int(R + 170 * s)                                        # the rest in full, near the lamp only
    x0, x1, y0, y1 = max(0, int(x) - b), min(w, int(x) + b), max(0, int(y) - b), min(h, int(y) + b)
    if x1 <= x0 or y1 <= y0:
        return out
    yy, xx = np.mgrid[y0:y1, x0:x1].astype("f4")
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    disc = np.clip(R + .7 - d, 0, 1)
    rim = 1 + .35 * np.exp(-((d - R) / (1.5 * s + .08 * R)) ** 2) * (R > 4 * s)
    e = power * 60 * min(1, (core * s / R) ** 1.15)
    g = power * glow * .34 * np.maximum(0, 1 / (1 + (d / (7 * s + R)) ** 2) ** 1.5 - 1 / (1 + (b / (7 * s + R)) ** 2) ** 1.5)
    hot = np.clip(1 - d / max(R * .8, .8), 0, 1)[..., None] * min(1., 5 * s / R)
    out[y0:y1, x0:x1] += (disc * rim * e)[..., None] * (c + hot * np.array([0, .45, .22], "f4")) + g[..., None] * c * np.array([1, 1, 1.2], "f4")
    return out


def lamp_at(img, cam, fx, fy, blur=.32, power=1., core=1.6):
    """The lamp at a place in the frame (0..1), for a cut that must land on it or words that must stay clear of it."""
    f = np.subtract(cam["at"], cam["pos"]); f = f / np.linalg.norm(f)
    r = np.cross(f, [np.sin(cam.get("roll", 0)), np.cos(cam.get("roll", 0)), 0]); r /= np.linalg.norm(r)
    k = 2 * np.tan(np.radians(cam["fov"]) / 2) * 12
    h, w = img.shape[:2]
    return lamp(img, dict(cam, ap=cam.get("ap", 0) * blur), np.array(cam["pos"]) + f * 12 + r * (fx - .5) * k * w / h - np.cross(r, f) * (fy - .5) * k, power, core=core)


POST = """#version 410
uniform sampler2D im, b0, b1, b2, hl; uniform vec2 R; uniform vec4 blo, tint; uniform vec3 lift; uniform float vig, sat, gam, con, gr, gs; uniform int fr; out vec4 O;
uint H(uint x) { x ^= x >> 16u; x *= 0x7feb352du; x ^= x >> 15u; x *= 0x846ca68bu; return x ^ (x >> 16u); }
float rn(ivec2 p, int c) { uint u = H(uint(p.x) + H(uint(p.y) + H(uint(fr * 5 + c)))); uint v = H(u); return sqrt(-2. * log(max(float(u) / 4294967296., 1e-7))) * cos(6.2831853 * float(v) / 4294967296.); }
float grain(vec2 p) { float s = 0., w = 0.; ivec2 i = ivec2(floor(p)); for (int y = -2; y < 3; y++) for (int x = -2; x < 3; x++) { float k = exp(-float(x * x + y * y) / (2. * gs * gs)); s += k * rn(i + ivec2(x, y), 0); w += k * k; } return s / sqrt(w); }
vec3 bic(sampler2D t, vec2 u) { vec2 s = vec2(textureSize(t, 0)); vec2 p = u * s - .5, f = fract(p); p -= f; vec2 w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f * f + 3. * f * f * f) / 6., w3 = f * f * f / 6., w2 = 1. - w0 - w1 - w3;
  vec2 a = w0 + w1, b = w2 + w3, c = p - .5 + w1 / a, d = p + 1.5 + w3 / b; return ((texture(t, (c + 0.) / s + 0. / s).rgb * a.x + texture(t, vec2(d.x, c.y) / s).rgb * b.x) * a.y + (texture(t, vec2(c.x, d.y) / s).rgb * a.x + texture(t, d / s).rgb * b.x) * b.y); }
void main() { vec2 u = gl_FragCoord.xy / R; vec3 x = texelFetch(im, ivec2(gl_FragCoord.xy), 0).rgb;
  x = x * (1. - blo.x) + blo.x * (.5 * bic(b0, u) + .3 * bic(b1, u) + .2 * bic(b2, u)); x += blo.y * bic(hl, u) * vec3(1., .28, .10);
  vec2 q = gl_FragCoord.xy - R * .5; x *= 1. - vig * dot(q, q) / dot(R * .5, R * .5);
  x = mix(vec3(dot(x, vec3(.2126, .7152, .0722))), x, sat); x = max(x, 0.) + lift; x = clamp(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0., 1.); x = pow(x, vec3(1. / gam)); x = clamp(.5 + (x - .5) * con, 0., 1.);
  float l = (x.r + x.g + x.b) / 3.; x += grain(gl_FragCoord.xy) * gr * (.35 + 1.3 * sqrt(l) * (1. - .6 * l)); x += (float(H(uint(gl_FragCoord.x) + H(uint(gl_FragCoord.y) + uint(fr)))) / 4294967296. - .5) / 255.; O = vec4(clamp(x, 0., 1.), 1); }"""
_post = {}


def post(x, small, uni):
    """The last step, on the card: glow, falloff, film curve, grain."""
    c = ctx(); h, w = x.shape[:2]
    if (w, h) not in _post:
        p = c.program(vertex_shader=VERT, fragment_shader=POST)
        o = c.texture((w, h), 3, dtype="f1", alignment=1)
        _post[w, h] = p, c.vertex_array(p, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "v")]), o, c.framebuffer([o]), {}
    p, v, o, f, tx = _post[w, h]
    for i, (k, a) in enumerate({"im": x, **small}.items()):
        a = np.ascontiguousarray(a, dtype="f4")
        if k not in tx:
            tx[k] = c.texture((a.shape[1], a.shape[0]), 3, dtype="f4", alignment=1)
            tx[k].repeat_x = tx[k].repeat_y = False
        tx[k].write(a.tobytes()); tx[k].use(i); p[k].value = i
    for k, a in {**uni, "R": (w, h)}.items():
        p[k].value = a
    c.disable(moderngl.BLEND); f.use(); f.viewport = (0, 0, w, h); v.render(); c.finish()
    return np.frombuffer(f.read(components=3, alignment=1), "u1").reshape(h, w, 3)
