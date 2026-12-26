"""Things people lock online, each with the same keyhole in it. args: at (when each prints), out (when the sheet widens)"""
import numpy as np
from kit.riso import Layer, Press, breathe, ease, halftone


def hole(L, x, y, s, v=255):
    L.disc(x, y - 14 * s, 23 * s, v).poly([(x - 11 * s, y - 6 * s), (x + 11 * s, y - 6 * s), (x + 20 * s, y + 48 * s), (x - 20 * s, y + 48 * s)], v)


def phone(Y, U, B, x, y, s):
    B.rect(x - 95 * s, y - 180 * s, 190 * s, 360 * s, 26 * s); Y.rect(x - 82 * s, y - 150 * s, 164 * s, 292 * s, 6 * s); B.rect(x - 82 * s, y - 150 * s, 164 * s, 292 * s, 6 * s, 0)
    for j in range(3): U.rect(x - 64 * s, y + (62 + 24 * j) * s, (128 - 30 * j) * s, 10 * s, 3 * s, 255)
    hole(B, x, y - 40 * s, 1.3 * s)


def card(Y, U, B, x, y, s):
    U.rect(x - 215 * s, y - 135 * s, 430 * s, 270 * s, 22 * s, 150); B.rect(x - 215 * s, y - 100 * s, 430 * s, 56 * s)
    Y.rect(x - 180 * s, y - 8 * s, 74 * s, 58 * s, 9 * s); U.rect(x - 180 * s, y - 8 * s, 74 * s, 58 * s, 9 * s, 0)
    for j in range(4): B.rect(x + (-180 + 72 * j) * s, y + 84 * s, 52 * s, 14 * s)
    hole(B, x + 120 * s, y + 22 * s, 1.0 * s)


def mail(Y, U, B, x, y, s):
    q = [(x - 200 * s, y - 130 * s), (x + 200 * s, y - 130 * s), (x + 200 * s, y + 130 * s), (x - 200 * s, y + 130 * s)]
    U.poly(q, 70); B.line(q, 7 * s, closed=True); Y.poly([q[0], q[1], (x, y + 30 * s)]); U.poly([q[0], q[1], (x, y + 30 * s)], 0); B.line([q[0], (x, y + 30 * s), q[1]], 7 * s); hole(B, x, y - 66 * s, .9 * s)


def door(Y, U, B, x, y, s):
    B.rect(x - 120 * s, y - 200 * s, 240 * s, 400 * s); Y.rect(x - 100 * s, y - 180 * s, 200 * s, 380 * s); B.rect(x - 100 * s, y - 180 * s, 200 * s, 380 * s, 0, 0)
    for a in (-160, 30): U.rect(x - 76 * s, y + a * s, 152 * s, 140 * s, 0, 130)
    B.disc(x + 74 * s, y + 6 * s, 12 * s); hole(B, x + 74 * s, y + 46 * s, .55 * s)


def files(Y, U, B, x, y, s):
    Y.poly([(x - 190 * s, y - 130 * s), (x - 60 * s, y - 130 * s), (x - 30 * s, y - 95 * s), (x + 190 * s, y - 95 * s), (x + 190 * s, y + 140 * s), (x - 190 * s, y + 140 * s)])
    U.poly([(x - 160 * s, y - 60 * s), (x + 220 * s, y - 60 * s), (x + 190 * s, y + 140 * s), (x - 190 * s, y + 140 * s)], 110); hole(B, x, y + 26 * s, 1.2 * s)


def health(Y, U, B, x, y, s):
    B.rect(x - 150 * s, y - 185 * s, 300 * s, 370 * s, 12 * s); B.rect(x - 128 * s, y - 150 * s, 256 * s, 315 * s, 0, 0); U.rect(x - 60 * s, y - 210 * s, 120 * s, 60 * s, 10 * s, 255)
    q = [(-128, 40), (-60, 40), (-40, 0), (-14, 104), (16, -30), (38, 40), (128, 40)]; B.line([(x + a * s, y + (b + 50) * s) for a, b in q], 8 * s); Y.disc(x, y - 70 * s, 62 * s); hole(B, x, y - 80 * s, .8 * s)


KIT = [phone, card, mail, door, files, health]


class Shot:
    def __init__(self, w, h, a):
        self.w, self.h, self.a, self.p, self.look = w, h, a, Press(w, h, "cream", 61, (.5, .4), 1.3), {}

    def frame(self, t, dt, spp, n):
        w, h, a = self.w, self.h, self.a; Y, U, B = Layer(w, h), Layer(w, h), Layer(w, h)
        e = float(ease((t - a["out"]) / a.get("wide", 1.6))); z = .98 * (.13 / .98) ** e; W, H = 640, 540
        nx, ny = int(960 / (W * z)) + 2, int(540 / (H * z)) + 2
        for j in range(-ny, ny + 1):
            for i in range(-nx, nx + 1):
                inside = -1 <= i <= 1 and 0 <= j <= 1; k = ((i + 1) % 3 + 3 * (j % 2)) if inside else int(np.random.default_rng(abs(i * 733 + j * 97 + 5000)).integers(6))
                if inside and t < a["at"][k] or not inside and e <= 0: continue
                p = 1 + .16 * (1 - ease((t - a["at"][k]) / .16)) if inside else 1
                x, y = 960 + (i * W) * z, 540 + ((j - .5) * H) * z
                if -300 * z < x < 1920 + 300 * z and -300 * z < y < 1080 + 300 * z: KIT[k](Y, U, B, x, y, z * p)
        return self.p.pull([("yellow", Y), ("teal", np.where(U.f() > .9, U.f(), halftone(U.f(), 8, 20)).astype("f4")), ("black", B)], n, (960, 540), breathe(t))
