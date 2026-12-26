"""Section 3 by ear: relays and electric light; then clockwork; then nearly nothing. The intermission is a room that will not stop clapping."""
import numpy as np
from shots.charcoal import marks
from sound import R, T, Bus, add, bp, clunk, db, fade, hp, late, lp, modes, nz, rng, room


def tick(f=1.):
    return add(modes([1900 * f, 3300 * f], [1, .5], [.006, .004], .04), .4 * bp(nz(.02), 1200, 6000) * np.exp(-T(.02) / .002))


def ring(f, d):
    return modes([f, f * 2.76, f * 5.4], [1, .4, .15], [d, d * .5, d * .25], d * 4)


def hum(d, f=100, a=.3, b=.1):
    t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.3 for k in (1, 2, 3, 5)), a, b)


def door(d=1.5):
    t = T(d); f = 210 + 90 * np.sin(np.pi * t / d); return fade(np.sign(np.sin(2 * np.pi * np.cumsum(f) / R)) * (rng.random(len(t)) < .16) * .5 + .12 * bp(nz(d), 300, 1500), .1, .3)


def claps(d, people, near=6):
    """Hands: every pair with its own pitch, its own pace, and no agreement."""
    y = np.zeros((int((d + .3) * R), 2))
    for i in range(people):
        f, v, p = rng.uniform(750, 1900), rng.uniform(3.4, 5.2), rng.uniform(-1, 1); g = (1. if i < near else .30) * rng.uniform(.6, 1); q = rng.uniform(0, .3); m = int(.05 * R); k = bp(nz(.05), f * .55, f * 2.1) * np.exp(-T(.05) / rng.uniform(.006, .012)); k /= np.abs(k).max()
        while q < d:
            j = int(q * R); s = g * rng.uniform(.5, 1); y[j:j + m, 0] += k * s * np.sqrt((1 - p) / 2); y[j:j + m, 1] += k * s * np.sqrt((1 + p) / 2); q += rng.normal(1 / v, .016)
    return y[:int(d * R)]


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}; A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}; dry, near, hall = Bus(n), Bus(n), Bus(n)
    for k, i, g in (("301", None, 0), ("303", 0, -22), ("315", 1, -27), ("320", 2, -31)):        # the hall, and a door in it
        a, b = S[k]; hall.put(fade(lp(nz(b - a), 260), .4, .1), a, -38)
        if i is not None:
            o = a + A[k]["open"][i]; near.put(tick(.55), o - .04, g - 2); hall.put(door(), o, g - 6, (-.4, 0, .4)[i]); d = b - o
            if i == 0: near.put(hum(d, 100, .7, .02), o, -29)
            if i == 1: near.put(lp(hum(d, 55, .7, .05), 400), o, -32)
    for q in A["302"]["at"]: near.put(clunk(120, .6, 1.2), S["302"][0] + q, -20); near.put(ring(1750, .12), S["302"][0] + q, -30)
    a, b = S["304"]; r = np.random.default_rng(256)           # discs, each with its own small click, thinning out to one
    for q in np.sort(r.uniform(0, 1, 420)) ** .85 * A["304"]["out"]: near.put(tick(r.uniform(.8, 1.5)), a + q, -34 + r.uniform(-5, 2), r.uniform(-.7, .7))
    near.put(tick(.8), a + A["304"]["out"] + .35, -21, -.5)
    a = S["305"][0]; t = T(.42); z = np.sin(2 * np.pi * 172 * t) * (.6 + .4 * np.sin(2 * np.pi * 29 * t)); near.put(fade(lp(z, 900), .01, .05), a + .3, -25, -.4)
    a = S["306"][0]; near.put(ring(880, .10), a + A["306"]["done"], -30); near.put(ring(1318, .14), a + A["306"]["done"] + .1, -30)
    a, b = S["307"]; t = T(b - a); w = np.stack([lp(hp(nz(b - a), 70), 380) * (.7 + .3 * np.sin(.9 * t + p)) for p in (0, 1.5)], 1); dry.put(fade(w, .2, .3), a, -28)
    a = S["308"][0]; m0, m1 = A["308"]["mark"]; near.put(fade(bp(nz(m1 - m0), 1400, 5200) * (.7 + .3 * np.sin(2 * np.pi * 7 * T(m1 - m0))), .04, .05), a + m0, -34, .1)
    a, b = S["309"][0], S["309b"][1]; a = S["309b"][0]; [near.put(ring(q, .10), S["309"][0] + .25 + .8 * i, -36, -.4 + .25 * i) for i, q in enumerate((1420, 1580, 1370, 1660))]; dry.put(fade(lp(nz(b - a), 700) + .5 * hum(b - a, 120, .1, .1), .3, .03), a, -37)                                      # fans
    c = S["309c"][0]; off = lambda s: c + s - 2.62            # by the clip's own seconds
    hall.put(add(clunk(52, 1., .7), .5 * ring(980, .2)), off(2.78), -9)
    for i in range(46): q = 3.9 + 2.6 * (i / 46) ** .72; hall.put(clunk(66 + i * .7, 1., .7), off(q), -22 + 8 * i / 46, (-1) ** i * .6)
    for i in range(70): q = 6.6 + 1.6 * (i / 70) ** .8; hall.put(clunk(76 + i * .5, .8, .8), off(q), -20 + 5 * i / 70, rng.uniform(-.8, .8))
    d = off(9.7) - off(3.9); t = T(d); near.put(fade(hum(d, 100, .01, .01) * (t / d) ** 1.3 + .25 * lp(nz(d), 2200) * (t / d) ** 2, .1, .02), off(3.9), -12)
    a, b = S["310"]; dry.put(fade(lp(nz(b - a), 420), .3, .3), a, -40)
    for q in (0, .55, 1.0, 1.4, *np.sort(rng.uniform(1.7, 4.2, 26))): near.put(tick(.6), a + .02 + q, -24 if q < 1.5 else -31, rng.uniform(-.7, .7))
    a, b = S["311"]; f = A["311"]["find"]                      # glass, a scale of it, and one that is right
    for i, q in enumerate(np.linspace(.1, f + .8, 34)): near.put(ring(392 * 2 ** (rng.choice([0, 2, 4, 7, 9, 12, 14, 16]) / 12) * (2 if i > 16 else 1), .22), a + q, -38 + 5 * i / 34, rng.uniform(-.8, .8))
    for i, k in enumerate((523.25, 659.25, 783.99, 1174.66)): hall.put(ring(k, 1.1), a + f + 1.05 + .03 * i, -24)
    a, b = S["312"]
    for i in range(44): near.put(add(tick(.7), .6 * ring(rng.uniform(900, 1500), .03)), a + A["312"]["go"] + .1 + i * .042 + rng.uniform(0, .05), -27, -.6 + 1.2 * i / 44)
    near.put(bp(nz(.9), 1100, 6500) * np.sin(np.pi * T(.9) / .9) ** 2, S["313"][0] + A["313"]["tear"] + .5, -31, .1)          # the page leaves the pad
    a, b = S["314"]
    for i in range(int((b - a) * 1.9)): near.put(add(clunk(105, .4, .3)[:int(.1 * R)], .5 * tick(.6)), a + .13 + i / 1.9, -26, (-1) ** i * .1); near.put(ring(2400, .02), a + .20 + i / 1.9, -42, .2)
    a, b = S["316"]
    for q in np.arange(.05, b - a, .125): near.put(tick(1.2), a + q, -36, -.4)
    for q in np.arange(.1, b - a, .5): near.put(tick(.7), a + q, -33, -.1)
    hall.put(add(clunk(46, 1.2, .8), late(.4 * ring(620, .3), .01)), a + A["316"]["click"], -15, .2)
    a = S["317"][0]; [near.put(add(clunk(150, .5, .8)[:int(.14 * R)], .4 * ring(1900, .05)), a + q[0], -24, -.2) for q in A["317"]["n"][1:]]; hall.put(clunk(60, 1., .5), a + A["317"]["age"], -21)
    a = S["318"][0]; near.put(ring(2093, .5), a + .5, -29); near.put(bp(nz(.4), 900, 5000) * np.sin(np.pi * T(.4) / .4), S["319"][0] + .2, -38); near.put(tick(.5), S["319"][0] + .55, -28); near.put(tick(.55), S["319"][0] + 1.7, -34)
    a = S["321"][0]                                           # a stick of charcoal
    def rub(at, d, g, f=1500): t = T(d); near.put(fade(bp(nz(d), f * .5, f * 3) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 4.6 * t))), .03, .06), at, g, .1)
    rub(a + .1, 1.2, -31); [rub(a + A["321"]["hard"] + .32 * i, .45, -30, 1100) for i in range(4)]; rub(a + A["321"]["yours"], .5, -31, 2100)
    a, b = S["322"]; rain = np.stack([bp(nz(b - a), 500, 5200) for _ in range(2)], 1); dry.put(fade(rain, .05, .05), a, -31)
    for q in rng.uniform(0, b - a - .1, 70): near.put(tick(rng.uniform(.4, .7)), a + q, -38 + rng.uniform(-4, 4), rng.uniform(-.8, .8))
    a, b = S["323"]; dry.put(fade(lp(nz(b - a), 380), .1, .1), a, -39); near.put(lp(hum(b - a, 120, .1, .1), 900), a, -45)
    a, b = S["324"]; near.put(lp(hum(b - a, 60, .05, .02), 500), a, -46)
    a, w = S["325"][0], A["325"]                              # forty-seven, under the words and never over them
    for i in range(47): u = np.linspace(0, 1, 2000); q = w["from"] + (w["to"] - w["from"]) * float(np.interp(i, marks(u), u)); near.put(fade(bp(nz(.10), 900, 4200), .01, .05), a + q, -39 + rng.uniform(-2, 1), -.4 + .8 * (i % 25) / 25)

    a, b = S["330"][0], S["334"][1]; d = b - a; y = claps(d, 130); t = np.arange(len(y)) / R; q = S["334"][0] - a; e = np.interp(t, [0, .5, S["332"][0] - a - .01, S["332"][0] - a, S["332"][1] - a, S["332"][1] - a + .01, q, q + 3.6, d - .6, d], [0, 1, 1, .42, .42, 1, 1, .75, .62, 0]); hall.put(y * e[:, None], a, -15)
    z = lambda: fade(lp(np.sin(2 * np.pi * 172 * T(.42)) * (.6 + .4 * np.sin(2 * np.pi * 29 * T(.42))), 900), .01, .05)
    near.put(z(), S["331"][0] + .15, -21); f = A["332"]["falls"]; [near.put(tick(.8), S["332"][0] + k[0] + .02 * j, -27) for k in f[1:] for j in range(7)]; near.put(clunk(58, 1., .3), S["332"][0] + f[-1][0] + .22, -19)
    g = S["334"][0]; near.put(z(), g + .1, -26, -.4); near.put(z(), g + .7, -26, .5)
    for q, p in zip(np.sort(rng.uniform(1.0, 3.6, 16)), rng.uniform(-.9, .9, 16)): near.put(z(), g + q, -31, p)
    a = S["334"][0]; near.put(tick(.45), a + (5.05 - A["334"]["in"]) / A["334"]["speed"], -17); near.put(lp(clunk(64, 1., .2), 700), a + (5.05 - A["334"]["in"]) / A["334"]["speed"], -20)
    out = dry.x + room(near.x, .22, .10, 5000, 11) + room(hall.x, 1.15, .42, 3800, 12); return out[:n]
