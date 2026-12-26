"""A nightstand by the light of a phone. The clip's table stops dead at a line; here it goes on into the dark, lit by the same light, frame by frame. args as glide"""
import cv2
import numpy as np
from kit import typeset
from shots import glide


class Shot(glide.Shot):
    def __init__(self, w, h, a):
        super().__init__(w, h, a); x, y = self.yx; e = 792 - .16 * (y - 740); E, B = e - 22, 915.; dx, dy = np.maximum(x - E, 0), np.maximum(y - B, 0)
        self.map = np.minimum(x, E), np.minimum(y, B); self.k = (np.exp(-dy / 62) * np.exp(-(dx / 105) ** 1.3) * np.clip((y - 757) / 26, 0, 1) * (1 + .10 * typeset.noise(1080, 1920, 1.6, 4) + .10 * cv2.GaussianBlur(np.random.default_rng(3).standard_normal((1080, 1920)).astype("f4"), (0, 0), sigmaX=60, sigmaY=1.2) * 8))[..., None].astype("f4")
        self.out = np.clip(np.maximum(dx, dy) / 7, 0, 1)[..., None] * (y > 757)[..., None]

    def at(self, s):
        x = super().at(s); b = cv2.GaussianBlur(x, (0, 0), 7); g = cv2.remap(b, *[m.astype("f4") for m in self.map], cv2.INTER_LINEAR) * np.maximum(self.k, 0); return x * (1 - self.out) + np.maximum(x * (self.yx[0] > 830)[..., None], g) * self.out
