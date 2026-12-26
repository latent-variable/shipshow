"""The note again, on the same screen, long after. The cursor waits under it. args: dur, lamp_at"""
import numpy as np
from shots import screen


def cam(self, t, T, rows):
    k = t / self.a["dur"]; k = k * k * (3 - 2 * k); p = np.array([.02 + .06 * k, -.02 - .08 * k, 0.]); z = 5.7 - .55 * k; return dict(pos=p + [.22, -.10, z], at=p, fov=33, focus=z, ap=.026), (3.4, 3.9, 15, .055, 330)


screen.CAMS["answer"] = cam


class Shot(screen.Shot):
    def __init__(self, w, h, a):
        super().__init__(w, h, dict(a, mode="note", cam="answer", offset=61.0))
