"""One page for every message, delivered by hand. A man with a case, and a long road of embassies. Three inks. args: lamp"""
import numpy as np
from kit.riso import Layer, Press, breathe, halftone


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.look = w, h, a, {}; self.p = Press(w, h, "white", 73, (.4, .3), 1.4)

    def frame(self, t, dt, spp, n):
        w, h = self.w, self.h; B, G, Y, T = (Layer(w, h) for _ in range(4)); Y.rect(0, 0, 1920, 800); X0 = -t * 330; G.rect(0, 800, 1920, 280)
        for i in range(9):                                              # embassies: steps, columns, a flag with nothing on it
            x = 120 + i * 760 + X0 * .8; k = i % 3
            if not -800 < x < 2000: continue
            Y.rect(x, 330 - 40 * k, 560, 470 + 40 * k, 0, 0); B.line([(x, 800), (x, 330 - 40 * k), (x + 560, 330 - 40 * k), (x + 560, 800)], 5); top = 330 - 40 * k; pd = [(x - 24, top), (x + 280, top - 130), (x + 584, top)]; G.poly(pd); B.line(pd, 5, 255, True)
            for j in range(6): c = x + 45 + j * 88; B.rect(c - 12, top + 40, 54, 14).rect(c - 12, 736, 54, 14); T.rect(c, top + 54, 30, 682 - top, 0, 110); B.line([(c, top + 54), (c, 736)], 3); B.line([(c + 30, top + 54), (c + 30, 736)], 3)
            for j in range(3): B.line([(x - 30 - 14 * j, 757 + 20 * j), (x + 590 + 14 * j, 757 + 20 * j)], 4)
            f = [(x + 280 + q * 150, top - 262 + 13 * np.sin(4 * q + t * 5 + i)) for q in np.linspace(0, 1, 9)]; B.line([(x + 280, top - 130), (x + 280, top - 275)], 7); P = f + [(u, v + 88) for u, v in f[::-1]]; Y.poly(P, 0); (G if k else T).poly(P, 255 if k else 130); B.line(P, 4, 255, True)
        for i in range(12): x = (i * 300 + X0) % 3600 - 300; Y.rect(x, 935, 150, 14)
        ph = t * 2 * np.pi * .95; H = np.array([930., 640 + 7 * np.cos(2 * ph)]); Z = Layer(w, h)                # the man
        leg = lambda q: (.52 * np.sin(q), max(0, np.cos(q)) * .95 + .06)
        def limb(o, a1, a2, l1, l2, wd): k = o + np.array([np.sin(a1), np.cos(a1)]) * l1; e = k + np.array([np.sin(a2), np.cos(a2)]) * l2; Z.line([o, k], wd).disc(*k, wd / 2).line([k, e], wd * .82); return e
        for q in (ph, ph + np.pi): u, b = leg(q); e = limb(H + (0, 90), u, u - b, 108, 112, 52); Z.poly([e + (-18, 0), e + (58, 14), e + (60, 30), e + (-20, 30)])
        S = H + (6, -148); Z.poly([S + (-58, -14), S + (52, -14), H + (64, 60), H + (72, 150), H + (-74, 150), H + (-58, 60)]); Z.disc(S[0] + 4, S[1] - 66, 43).rect(S[0] - 14, S[1] - 40, 34, 40); hy = S[1] - 92; Z.poly([(S[0] - 66, hy), (S[0] + 84, hy + 4), (S[0] + 84, hy + 15), (S[0] - 66, hy + 13)]).poly([(S[0] - 40, hy + 4), (S[0] - 32, hy - 48), (S[0] + 42, hy - 48), (S[0] + 50, hy + 4)])
        aa = -.32 * np.sin(ph); e = limb(S + (20, 14), aa, aa + .22, 92, 84, 38); C = Layer(w, h).rect(e[0] - 118, e[1] + 22, 236, 156, 14).line([e + (-34, 24), e + (-28, 0), e + (28, 0), e + (34, 24)], 11)
        for q in (Z, C): m = 255 - q.a; Y.a[:] = np.minimum(Y.a, m); G.a[:] = np.minimum(G.a, m); T.a[:] = np.minimum(T.a, m); B.a[:] = np.minimum(B.a, m) if q is C else np.maximum(np.minimum(B.a, m), q.a)
        Y.a[:] = np.maximum(Y.a, C.a); T.a[:] = np.maximum(T.a, (C.a * .45).astype("u1")); B.rect(e[0] - 118, e[1] + 92, 236, 7).rect(e[0] - 15, e[1] + 82, 30, 28, 4); B.line([(e[0] - 118, e[1] + 22), (e[0] + 118, e[1] + 22), (e[0] + 118, e[1] + 178), (e[0] - 118, e[1] + 178)], 6, 255, True)
        for j in range(5): u = e + np.array([-6 + j * 7, -4 + 9 * np.sin(j * .8)]); B.disc(u[0], u[1] + 6, 6, 255, 4, 30 * j, 3)
        return self.p.pull([("yellow", Y), ("green", np.maximum(G.f(), halftone(T.f(), 9, 30))), ("black", B)], n, self.a["lamp"], breathe(t))
