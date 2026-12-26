"""The cut between the two stories: a carrier lost and found. Snow, a torn sync line, and one frame of what is coming."""
import numpy as np
import cv2


class Shot:
    look = {}

    def __init__(self, w, h, a):
        self.w, self.h, self.a = w, h, a

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h
        r = np.random.default_rng(n + 90)
        a = cv2.resize(r.random((h * 480 // 1080, w * 640 // 1920)).astype("f4") ** 1.6, (w, h), interpolation=cv2.INTER_LINEAR)
        a = .25 * a + .75 * cv2.resize(r.random((h * 600 // 1080, w * 900 // 1920)).astype("f4") ** 2.2, (w, h), interpolation=cv2.INTER_NEAREST)
        y = np.arange(h)
        bar = (.5 + .5 * np.sin(2 * np.pi * (y / h * 1.3 + n * .012))) ** 2
        a = a * (.62 + .38 * bar[:, None])
        tear = (r.normal(0, 1, h // 40 + 1).repeat(40)[:h] * w * .03 * (r.random(h // 40 + 1).repeat(40)[:h] > .55)).astype(int)
        a = np.stack([np.roll(a[i], tear[i]) for i in range(h)])
        q = np.random.default_rng(90)                              # the torn lines drift; they do not jump about, or they strobe
        for _ in range(3):
            k = (q.integers(0, h - 30) + n * q.integers(2, 5) * h // 1080) % (h - 30)
            a[k:k + q.integers(3, 22)] *= q.uniform(1.2, 1.6)
        roll = int(((n * .012 + .3) % 1) * h)
        a[max(0, roll - 26):roll] *= .05
        x = np.stack([a, a * .98, a * .90], -1) * [.80, .79, .78][n % 3]
        x = cv2.GaussianBlur(x, (0, 0), 1.1 * h / 1080)
        x *= 255
        # the lamp holds still while everything else tears
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot(xx - w * self.a.get("x", .7), yy - h * self.a.get("y", .4)) * 1080 / h
        k = np.clip(7 - d, 0, 1)[..., None]
        g = np.exp(-d / 26)[..., None]
        x = x * (1 - .8 * g) + g * np.array([200, 20, 8]) + k * np.array([90, 90, 70])
        return np.clip(x, 0, 255).astype("u1")
