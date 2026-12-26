"""A lock, cut open. The flips are the teeth of the key: 1 is a high tooth, 0 a low one. Every pin must stop at the line.
mode 'check': the right key goes in, once. 'gap': finding above, checking below. 'run': keys, for as long as the real
search takes, then it turns and light comes through."""
import numpy as np
from kit.riso import BITS, Layer, Press, breathe, ease, halftone, spring

RIGHT = [int(b) for b in BITS]
N = len(RIGHT)
H1, H0 = 86, 34                                                     # tooth heights
PITCH, X0 = 104, 330                                                # pins, along the lock


def profile(x, bits):
    """height of the key's edge at x from its first tooth"""
    q = np.asarray(x, float) / PITCH; i = np.floor(q + .5).astype(int); f = q - i
    hh = np.array([H1 if b else H0 for b in bits]); g = lambda j: np.where((j >= 0) & (j < N), hh[np.clip(j, 0, N - 1)], np.where(j < 0, 60, 0.))
    a = np.abs(f); k = np.clip((a - .24) / .26, 0, 1); nb = np.where(f > 0, i + 1, i - 1)
    return g(i) * (1 - k * .5) + g(nb) * k * .5 - 22 * k * (1 - .0)


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}
        m = a["mode"]
        self.p = Press(w, h, dict(check="cream", gap="cream", run="buff")[m], 51, (.45, .35), 1.2)
        self.rng = np.random.default_rng(77)
        self.keys = [list(np.random.default_rng(900 + i).permutation(RIGHT)) for i in range(400)]
        self.keys = [k for k in self.keys if k != RIGHT]
        x = np.array(a.get("tries", [])); self.tries = x

    def lock(self, L, ox, oy, s, bits, slide, turn=0., jit=0., label=True):
        """L: dict of layers. slide 0 key outside .. 1 home. turn 0..1."""
        Y, U, B = L["Y"], L["U"], L["B"]
        P = lambda *q: [(ox + x * s, oy + y * s) for x, y in q]
        R = lambda lay, x, y, w, h, r=0, v=255: lay.rect(ox + x * s, oy + y * s, w * s, h * s, r * s, v)
        LN = 0                                                      # the shear line is y = 0
        R(U, 120, -330, 1290, 560, 26, 150); [B.line(P((120, -304), (146, -330), (1384, -330), (1410, -304), (1410, 204), (1384, 230), (146, 230), (120, 204)), 7 * s, closed=True)]
        q = abs(np.cos(np.pi * turn)); mid = 95                     # the plug, which turns
        R(U, 90, mid - 95 * q, 1350, 190 * q, 6, 0); R(Y, 90, mid - 95 * q, 1350, 190 * q, 6, 0)
        R(B, 90, mid - 95 * q, 1350, 190 * q, 0, 0)
        shade = int(150 * np.sin(np.pi * turn)) if 0 < turn < 1 else 0
        if shade: R(U, 90, mid - 95 * q, 1350, 190 * q, 6, shade)
        B.line(P((90, mid - 95 * q), (1440, mid - 95 * q), (1440, mid + 95 * q), (90, mid + 95 * q)), 6 * s, closed=True)
        front = turn < .5
        off = -(1 - slide) * 1500                                   # how far the key still has to come
        kb = 172                                                    # the key's spine
        xs = np.linspace(-90, (N - 1) * PITCH + 74, 260); prof = profile(xs, bits)
        tip = np.clip(((N - 1) * PITCH + 74 - xs) / 60, 0, 1); prof = prof * tip
        ky = lambda y: mid + (y - mid) * q * (1 if front else -1)
        if True:
            top = [(X0 + off + x, ky(kb - 26 - v)) for x, v in zip(xs, prof)]
            body = [(X0 + off - 420, ky(kb - 60))] + top + [(X0 + off + xs[-1], ky(kb)), (X0 + off - 420, ky(kb))]
            Y.poly(P(*body)); B.line(P(*body), 5 * s, closed=True)
            c = X0 + off - 560
            for lay, v in ((Y, 255),):
                lay.disc(ox + c * s, oy + 130 * s, 180 * s, v)
            B.disc(ox + c * s, oy + 130 * s, 180 * s, w=6 * s); Y.disc(ox + (c - 90) * s, oy + 130 * s, 40 * s, 0); B.disc(ox + (c - 90) * s, oy + 130 * s, 40 * s, w=5 * s)
            if label and front:
                for i, b in enumerate(bits):
                    B.text(str(b), "wheel", 62 * s, ox + (X0 + off + i * PITCH) * s, oy + (kb + 128) * s, "mm")
        ok = True
        for i in range(N):
            x = X0 + i * PITCH; lift = float(np.interp(x - X0 - off, xs, prof, left=0, right=0)) if front or turn >= .5 else 0
            if turn > 0: lift = H1 if RIGHT[i] else H0
            lift += jit * self.rng.uniform(-3, 3)
            pl = 146 - (H1 if RIGHT[i] else H0)                     # key pin: just the length that meets the line, on the right tooth
            top = kb - 26 - lift - pl; good = abs(top) < 5; ok &= good
            R(U, x - 25, -290, 50, 290, 0, 0)                       # its shaft
            B.line(P((x - 25, 0), (x - 25, -290), (x + 25, -290), (x + 25, 0)), 3.5 * s)
            dr = top if turn == 0 else 0
            R(B, x - 20, dr - 118, 40, 116, 5)                      # driver
            z = np.linspace(-286, dr - 120, 13); B.line(P(*[(x + (15 if j % 2 else -15), v) for j, v in enumerate(z)]), 4 * s)
            if front:
                y0, y1 = ky(top), ky(kb - 26 - lift)
                R(U, x - 20, y0, 40, max(2, y1 - y0 - 20), 4, 255); R(U, x - 20, y0, 40, 1, 0, 255)
                U.poly(P((x - 20, y1 - 22), (x + 20, y1 - 22), (x + 5, y1 - 3), (x - 5, y1 - 3)))
        B.line(P((60, 0), (1470, 0)), 3 * s)                        # the line itself
        return ok

    def out(self, L, n, lamp, t, extra=()):
        U = L["U"].f(); tone = np.where(U > .8, 1., halftone(U * .62, 8, 18)).astype("f4")
        return self.p.pull([("yellow", L["Y"]), ("teal", tone), ("black", L["B"]), *extra], n, lamp, breathe(t))

    def frame(self, t, dt, spp, n):
        a, w, h, m = self.a, self.w, self.h, self.a["mode"]; L = dict(Y=Layer(w, h), U=Layer(w, h), B=Layer(w, h)); B = L["B"]
        if m == "check":
            s = float(ease((t - a["in"]) / .62)); q = float(ease((t - a["turn"]) / .30))
            z = 1.16 + .010 * t
            self.lock(L, 960 - 765 * z, 560 - 20 * z, z, RIGHT, s, q)
            return self.out(L, n, (1808, 92), t)
        if m == "gap":
            lines = Layer(w, h)
            k = int(np.searchsorted(self.tries, t)); f = t - (self.tries[k - 1] if k else 0); d = (self.tries[k] - self.tries[k - 1]) if 0 < k < len(self.tries) else .1
            if t > a["find"]:
                s = min(1., .80 + .20 * float(ease(f / min(.10, d * .5)))) if d > .13 else 1.
                self.lock(L, 760, 300, .72, self.keys[k % len(self.keys)], s, 0, 1. if d < .13 else 0)
                B.text("slow", "print", 150, 90, 250, "ls").text("to find", "print", 92, 90, 356, "ls").text(f"{k:,} tried", "wheel", 58, 90, 452, "ls")
            if t > a["check"]:
                U = L["U"]
                s = float(ease((t - a["check"] - .05) / .40)); q = float(ease((t - a["check"] - .55) / .28))
                self.lock(L, 760, 840, .72, RIGHT, s, q)
                if t > a["check"] + .42: B.text("quick", "print", 150, 90, 790, "ls").text("to check", "print", 92, 90, 896, "ls")
                if q > .5: B.text("1 tried", "wheel", 58, 90, 992, "ls")
            B.line([(0, 540), (1920, 540)], 7)
            return self.out(L, n, (1846, 60), t)
        T = 2 ** 32 / 1e9; r = max(0., t - a["go"])                  # 'run'
        k = int(r * 30); done = r >= T
        q = float(ease((r - T) / .30)); z = 1.02 + .02 * min(r, T)
        self.lock(L, 960 - 765 * z, 430, z, RIGHT if done else self.keys[k % len(self.keys)], 1., q, 0 if done or r == 0 else 1.6, label=True)
        B.text(f"{int(2 ** 32 if done else r and r * 1e9 // 10 ** 6 * 10 ** 6 + np.random.default_rng(n).integers(10 ** 6)):,}", "wheel", 118, 90, 1010, "ls").text(f"{min(r, T):.2f} s", "wheel", 118, 1830, 1010, "rs")
        o = r - T - a.get("open", .5)
        x = self.out(L, n, (1830, 70), t)
        if o > 0:                                                   # the door
            e = float(ease(o / .55)) ** 1.6; c = 960 * self.h / 1080; hw = e * 1000 * self.h / 1080
            xx = np.arange(self.w)[None, :] ; m0 = np.clip(hw - np.abs(xx - c) + .5, 0, 1) * np.ones((self.h, 1))
            gl = np.clip(np.exp(-np.maximum(np.abs(xx - c) - hw, 0) / (90 * self.h / 1080)), 0, 1) * min(1, o * 6)
            y = x.astype("f4") / 255; y = y + gl[..., None] * np.array([1., .93, .76], "f4") * .8; y = y * (1 - m0[..., None]) + m0[..., None] * np.array([1., .985, .94], "f4")
            x = (np.clip(y, 0, 1) * 255).astype("u1")
        return x
