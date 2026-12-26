"""A clip played by the voice: each word says how far the take has got. Something that swings is played at a pace that lands on the clip's own frames, so nothing is ever made up between two of them.
args: file, play ((t, clip second), ...), zoom, fade, grain"""
import numpy as np
from shots import glide


class Shot(glide.Shot):
    def __init__(self, w, h, a):
        p = [q for q in a["play"]]; self.T, self.C = [q[0] for q in p], [q[1] for q in p]; super().__init__(w, h, dict(a, speed=.99))

    def at(self, s):
        t = s / .99; c = float(np.interp(t, self.T, self.C)); return self.src(round(c * self.fps)).astype("f4")
