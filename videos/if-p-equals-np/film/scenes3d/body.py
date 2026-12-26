"""Her clothes: a heavy robe over a shirt, seated at the table or standing. cm, she faces -y, floor z=0."""
import sys, json
from sdf import *

SEAT = dict(pel=(0, 2, 56), chest=(0, -5, 88), neck=(0, -11, 110), sh=((-18, -8, 103), (18, -8, 103)), el=((-27, -26, 80), (26, -27, 80)), wr=((-13, -50, 80), (17, -51, 80)),
            kn=((-11, -42, 52), (11, -43, 51)), an=((-10, -36, 8), (10, -40, 8)), head=((0, -15.5, 126), 16, 0))
STAND = dict(pel=(0, 0, 94), chest=(0, 0, 124), neck=(0, -2, 146), sh=((-18, 0, 139), (18, 0, 139)), el=((-22, 3, 113), (25, 0, 114)), wr=((-20, -8, 90), (12, -17, 112)),
             kn=((-8, -2, 50), (8, -3, 50)), an=((-8, 2, 9), (9, 1, 9)), head=((0, -6, 162), 4, 0))


def robe(J, stand):
    P, C, Nk = (np.array(J[k], float) for k in ('pel', 'chest', 'neck'))
    def f(p):
        s = p.copy(); s[:, 0] = np.abs(s[:, 0])
        d = ell(p, C + (0, 1, 0), (16.5, 11.5, 20))
        d = smin(d, cap(p, J['sh'][0], J['sh'][1], 5.2), 6)
        d = smin(d, cap(p * V(1, 1, 1), Nk + (0, 3, -3), C + (0, 6, 4), 6.5, 9), 6)
        d = smin(d, ell(p, (C + P) / 2 + (0, 0, -2), (15, 11.5, 18)), 6)
        d = smin(d, ell(s, C + (7.5, -10, -2), (6.5, 5.5, 7)), 5)
        d = smin(d, ell(p, P, (19.5, 15.5, 14)), 7)
        # skirt of the robe
        for i in (0, 1):
            k, a = np.array(J['kn'][i], float), np.array(J['an'][i], float)
            d = smin(d, cap(p, P + ((-1, 1)[i] * 8, 0, 0), k, 11, 9.5 if not stand else 12), 6)
            d = smin(d, cap(p, k, k + (a - k) * .72, 9 if not stand else 12, 10 if not stand else 14.5), 6 if stand else 3)
        # sleeves, open at the wrist
        for i in (0, 1):
            S, E, W = (np.array(J[k][i], float) for k in ('sh', 'el', 'wr'))
            d = smin(d, cap(p, S, E, 6.2, 6.0), 4)
            sl = cap(p, E, W, 5.8, 6.4); ax = (W - E) / np.linalg.norm(W - E); u = (p - V(*W)) @ V(*ax)
            sl = np.maximum(sl, u + 1.5 + .8 * vnoise(p * .25, 5)); sl = np.maximum(sl, -np.maximum(cap(p, E + (W - E) * .55, W + ax * 6, 4.6, 5.6), -8 - u))
            d = smin(d, sl, 2.0)
            e2 = gauss(length(p - V(*E)), 9)
            d = d + e2 * .9 * vnoise(np.stack([(p @ V(*ax)) * .42, p[:, 2] * .12], 1), 6 + i)
        # shawl collar, crossing low on the chest
        for i in (-1, 1):
            c = spline([Nk + (0, 7.5, 1), Nk + (i * 6.3, 4, .5), Nk + (i * 7.2, -4, -5), C + (i * 5.0, -14.5, 8), C + (i * 1.2, -15.5, -8), (P + C) / 2 + (-i * 3, -13, 0)], 26)
            d = smin(d, poly(p, c, np.interp(np.linspace(0, 1, 26), [0, .5, 1], [2.0, 2.6, 1.9])), 1.0)
        # cloth hangs in long folds
        n = 1 - np.abs(vnoise(p * V(.13, .13, .035), 1)); m = 1 - np.abs(vnoise(p * V(.27, .27, .07) + 3, 2))
        low = np.clip((C[2] - 6 - p[:, 2]) / 40, .25, 1)
        d = d - (1.5 * (n - .6) + .7 * (m - .6)) * low
        wt = (C + P) / 2 - (0, 0, 5)
        if stand: d = d + 1.3 * gauss(p[:, 2] - wt[2], 2.2) * (np.abs(p[:, 0]) < 17)
        return d
    return f


def shirt(J):
    Nk = np.array(J['neck'], float); C = np.array(J['chest'], float)
    def f(p):
        s = p.copy(); s[:, 0] = np.abs(s[:, 0])
        d = smin(ell(p, C + (0, 0, 2), (13, 13.2, 17)), cap(p, Nk + (0, 2, -8), Nk + (0, 1.5, -2), 6.4, 5.6), 6)
        # stand and fold of the collar, open at the throat
        q = p - V(*(Nk + (0, 2.3, 1.5))); r = length(q * V(1, .92, 0)); a = np.arctan2(np.abs(q[:, 0]), -q[:, 1])
        top = 3.2 - 1.2 * np.cos(a); flare = 5.9 + .10 * np.clip(top - q[:, 2], 0, 9) ** 1.4
        tip = -1.8 - 4.2 * gauss(a - .62, .34)
        co = np.maximum(np.maximum(np.abs(r - flare) - .22, q[:, 2] - top), np.maximum(tip - q[:, 2], (.36 - a) * 7))
        d = np.minimum(d, co)
        vee = np.maximum((s[:, 0] - (p[:, 2] - C[2] - 4) * .28), p[:, 1] - (Nk[1] - 1))
        return smax(d, -np.maximum(vee, -(p[:, 2] - C[2] - 6)), .6)
    return f


def chest(J):
    Nk = np.array(J['neck'], float); C = np.array(J['chest'], float)
    def f(p):
        s = p.copy(); s[:, 0] = np.abs(s[:, 0])
        d = smin(ell(p, C + (0, .8, 3), (12.5, 12.4, 17)), cap(p, Nk + (0, 2, -9), Nk + (0, 2.2, 0), 6.0, 4.6), 5)
        d = smin(d, poly(s, spline([(1.6, Nk[1] - 4.6, Nk[2] - 6.6), (6, Nk[1] - 4.4, Nk[2] - 5.6), (12, Nk[1] - 1, Nk[2] - 4.2)], 10), .75), 1.4)
        return smax(d, -sph(p, Nk + (0, -5.6, -5.0), 1.3), 1.4)
    return f


if __name__ == '__main__':
    for n, J in (('seat', SEAT), ('stand', STAND)):
        z = J['neck'][2]
        v, f = mesh(robe(J, n == 'stand'), (-42, -62, 0), (42, 28, z + 8), .55); np.savez(f'mesh/robe-{n}.npz', v=v, f=f); print(n, len(v))
    J = STAND; C, Nk = J['chest'], J['neck']
    v, f = mesh(shirt(J), (-16, -18, C[2] - 12), (16, 18, Nk[2] + 8), .2); np.savez('mesh/shirt.npz', v=v, f=f); print('shirt', len(v))
    v, f = mesh(chest(J), (-16, -18, C[2] - 12), (16, 18, Nk[2] + 4), .25)
    np.savez('mesh/chest.npz', v=v, f=f, c=np.tile(V(.52, .32, .235), (len(v), 1)) * (1 + .1 * vnoise(v * .6, 9))[:, None])
