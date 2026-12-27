"""The code book from under the page, open again, and it has to be made from nothing: every line has its number, and almost none has a word.
Words are written in, one at a time and slowly. Most lines are still blank when it is left. The numbers and words are ours. args: fill (when each word starts), dur, lamp"""
import numpy as np
from kit import gl, typeset
from kit.look import drift, ease
from kit.riso import Layer
from shots.codebook import LEFT, RIGHT, SRC

DONE = ((0, 7), (1, 2))                                           # (page, line), written before we came: page 0 is the left one
NEXT = ((1, 4), (0, 3), (1, 8), (0, 9), (1, 6), (0, 5))           # and the order they come in now
TAKES = .85                                                       # seconds to write one word
ROWS = {(p, l): 2. for p, l in DONE} | {q: f"P[{i + 2}]" for i, q in enumerate(NEXT)}          # no two of them are neighbours, so a loop or a tail may use half of the blank line beside it
MORE = "uniform sampler2D rw, lw;\nfloat word(sampler2D s, int page, vec2 u) { float y = (u.y * 1080. - 98.) / 88.5, k = -1.; " + "".join(f"if (page == {p} && abs(y - {l}.) < 1.) k = {k}; " for (p, l), k in ROWS.items()) + "return textureLod(s, u, 0.).r * smoothstep(0., .012, k - u.x); }\n"


def leaf(n, start, seed, words=None, page=0):
    """The numbers and the rules; or, with words, only the words, by hand. The same places as in codebook."""
    L = Layer(1200, 1605); u = 1080 / 1605; r = np.random.default_rng(seed); g = start; y = 98; WW = 1200 * u
    for i in range(n):
        if words and (page, i) in ROWS: L.text(words[i], "hand", 92, 372 + r.uniform(-4, 14), y - 2 + r.uniform(-3, 3), "lm", r.normal(0, 1.2))
        elif not words: L.text(f"{g:04d}", "typed", 74, 105, y, "lm").line([(100, y + 44), (WW - 80, y + 44)], 1.6)
        g += int(r.integers(3, 29)); y += 88.5
    if not words: L.line([(338, 40), (338, 1040)], 3)
    return (typeset.ink(L.f(), seed, .12, 1.2, 2.3) * 255).astype("u1")


class Shot:
    def __init__(self, w, h, a):
        s = SRC.replace("void scene(", MORE + "void scene(", 1)
        for old, new in (("float m = textureLod(rt, vec2(p.x / 1.6, p.z / 2.14 + .5), 0.).r;", "vec2 uv = vec2(p.x / 1.6, p.z / 2.14 + .5); float m = textureLod(rt, uv, 0.).r, wd = word(rw, 1, uv);"),
                         ("float m = textureLod(lf, vec2(1. - q.x / 1.6, q.z / 2.14 + .5), 0.).r;", "vec2 uv = vec2(1. - q.x / 1.6, q.z / 2.14 + .5); float m = textureLod(lf, uv, 0.).r, wd = word(lw, 0, uv);")):
            assert s.count(old) == 1; s = s.replace(old, new)
        assert s.count("mix(al, vec3(.030), m)") == 2; s = s.replace("mix(al, vec3(.030), m)", "mix(mix(al, vec3(.030), m), vec3(.018, .030, .095), wd * .95)")
        self.a = a; self.s = gl.Scene(s, w, h, dict(pg=np.zeros((8, 8), "u1"), rt=leaf(11, 3071, 5), lf=leaf(11, 2418, 6), rw=leaf(11, 3071, 5, RIGHT, 1), lw=leaf(11, 2418, 6, LEFT)))
        self.look = dict(exposure=1.30, vignette=.5, grain_=.026, bloom=.05, halation=.03, tint=(1.03, 1., .94))

    def cam(self, t):
        k = float(ease(t / self.a["dur"])); return dict(pos=np.array([-.34 + .30 * k, 2.30 - .10 * k, 1.50 - .06 * k]) + drift(t, .005, 9), at=[-.06 + .16 * k, .1, -.02], fov=44, focus=2.65, ap=.012, roll=-.05 + .03 * k)

    def frame(self, t, dt, spp, n):
        F = self.a["fill"]; end = .40 + .50                       # a word is over before this much of the page's width
        p = lambda u: [-9., np.pi] + [.40 + (end - .40) * float(np.clip((u - F[i]) / TAKES, 0, 1)) if i < len(F) and u > F[i] else -1. for i in range(len(NEXT))]
        x = self.s.render(self.cam, t, dt, spp, [((2.3, 2.2, -1.7), .16, (30, 24, 14.5), None, -1), ((-3, 3, 3), 1., (.5, .8, 1.0), None, -1)], p=p, seed=n); return gl.lamp_at(x, self.cam(t), *self.a["lamp"], 0, 1.)
