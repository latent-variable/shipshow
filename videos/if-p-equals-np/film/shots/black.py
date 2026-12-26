"""Nothing."""
import numpy as np


class Shot:
    def __init__(self, w, h, a):
        self.x, self.look = np.zeros((h, w, 3), "u1"), {}

    def frame(self, t, dt, spp, n):
        return self.x
