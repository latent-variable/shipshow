"""The drawers from the opening, years on: no hand, no push. One is open and stays open. args: out, dur, off (when the light goes)"""
import numpy as np
from kit import gl, typeset
from kit.look import drift
from shots import drawer


class Shot(drawer.Shot):
    def __init__(self, w, h, a):
        super().__init__(w, h, a); self.look.update(tint=(.95, 1., 1.05), exposure=1.7, vignette=.7)
        it = [(str(1942 + i), "typed", 128, 256, i * 160 + 84, "mm") for i in range(8)]
        self.s.set_tex("cd", (typeset.ink(typeset.mask(512, 1280, it), 2, .3, .8, 1.8) * 255).astype("u1"))

    def cam(self, t):
        k = t / self.a["dur"]
        return dict(pos=np.array([-1.9 + .35 * k, 1.15, 3.6 - .25 * k]) + drift(t, .006, 44), at=[.05, .10, .45], fov=44, focus=3.5, ap=.024, roll=.01)

    def frame(self, t, dt, spp, n):
        L = [((2.9, 2.4, 1.5), .18, (17, 22, 26), None, -1), ((.3, 2.6, .9), .10, (4.2, 3.2, 2.0), None, -1), ((-3, 1, 4.5), .8, (3.4, 3.8, 4.6), None, -1)]
        x = self.s.render(self.cam, t, dt, spp, L, lambda u: [self.a["out"], 1.], seed=n)
        return gl.lamp(x, self.cam(t), (.72, .66, .03), 1., core=2.2)
