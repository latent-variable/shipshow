"""Section 1 by ear: a print shop, a lock, a thread, then a desert. All of it arithmetic."""
import numpy as np
from sound import R, T, Bus, add, bp, clunk, db, fade, hp, late, lp, modes, nz, ratchet, rng, stage


def ring(f=3100, d=.5):
    return modes([f, f * 1.51, f * 2.31, f * 2.92], [1, .6, .4, .25], [d, d * .7, d * .5, d * .3], d * 4)


def tick(f=1.):
    return add(modes([1900 * f, 3300 * f], [1, .5], [.006, .004], .04), .4 * bp(nz(.02), 1200, 6000) * np.exp(-T(.02) / .002))


def thump(f=78):
    """A press closing on paper."""
    t = T(.35)
    return add(np.sin(2 * np.pi * (f + 24 * np.exp(-t / .015)) * t) * np.exp(-t / .06), .4 * bp(nz(.10), 250, 2200) * np.exp(-T(.10) / .012))


def slide(d, a=900, b=6000):
    t = T(d)
    return bp(nz(d), a, b) * np.sin(np.pi * t / d) ** .7


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}
    A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}
    dry, near, hall = Bus(n), Bus(n), Bus(n)
    des = S["129"][0]
    air = np.stack([lp(hp(nz(des), 60), 420) for _ in range(2)], 1)
    dry.x[:len(air)] += fade(air / air.std() * db(-54), .6, 1.)

    for q in A["101"]["at"]:                                  # three passes of the roller
        near.put(fade(slide(.5, 120, 1600), .02, .1), q - .03, -17, -.2); near.put(thump(70), q + .42, -13, .1)
    near.put(ring(3000, .7), A["101"]["up"], -20, .3)
    a, b = S["102"]                                           # it hums as it turns
    for q in np.arange(a + .15, b - .1, .30): near.put(slide(.20, 700, 3200), q, -30, .4 - .35 * (q - a))

    a = S["103"][0]
    near.put(tick(.8), a + A["103"]["open"], -24, 0); near.put(slide(.35, 200, 1800), a + A["103"]["open"], -30); near.put(slide(.22, 1500, 7000), a + A["103"]["rise"], -30, .1)
    a, b = S["104"]
    for q in np.arange(a, b, .42): near.put(slide(.2, 900, 5000), q, -33, .2)
    a, b = S["105"]                                           # a dialling tone, then not even that
    t = T(b - a - .55); near.put(fade(np.sin(2 * np.pi * 350 * t) + np.sin(2 * np.pi * 440 * t), .01, .005), a, -36, .25); near.put(tick(.7), b - .55, -23, .25)

    a, b = S["106"]; st = A["106"]["steps"]
    near.put(ring(3300, .5), a + .05, -28)
    for i, q in enumerate(st):
        g = -22 - .25 * max(0, i - 9)
        near.put(thump(84 - min(i, 12) * 1.6), a + q + (.30 if i < 5 else .12), g, (-.3 if i % 2 else .3)); near.put(tick(1 + .03 * i), a + q, g - 6)

    a, b = S["106b"]; t0 = A["106b"]["in"]                    # sheet after sheet of coins going over
    for i, q in enumerate((5.1, 5.4, 5.7, 6.0, 6.22, 6.4, 6.55, 6.68, 6.8)):
        m = min(5 + i * 5, 34); y = np.zeros(int(.5 * R))
        for _ in range(m):
            k = ring(rng.uniform(2300, 4600), .04); o = int(abs(rng.normal(0, .035)) * R); y[o:o + len(k)] += k[:len(y) - o]
        near.put(y, a + q - t0, -23, .4 * (-1) ** i); near.put(thump(80 - 2 * i), a + q - t0, -24 + .4 * i)
    a, b = S["107"][0], S["107b"][1]
    near.put(ratchet(np.arange(0, b - a - .1, 1 / 22.), b - a), a, -31, .2); dry.put(fade(bp(nz(b - a), 90, 700), .1, .1), a, -38)
    a, b = S["108"]; go = A["108"]["go"]; d = 2 ** 32 / 1e9  # four and a bit seconds, no more
    near.put(tick(.7), a + go, -21); near.put(ratchet(np.arange(0, d, 1 / 31.), d), a + go, -29, -.1); near.put(clunk(92, .8, 1.), a + go + d, -19)
    a, b = S["109"]; g = A["109"]["grow"]
    u = np.linspace(0, 1, 2000); yr = u ** 1.7 * .55 + .45 * (u * u * (3 - 2 * u))
    near.put(ratchet(np.interp(np.arange(1, 584, 4) / 584, yr, u) * g, g), a, -32, -.3); near.put(modes([61, 92, 143], [1, .6, .3], [.5, .4, .2], 1.4), a + g, -25, -.2)
    a, b = S["110"]; m = A["110"]["marks"]
    near.put(ratchet(np.interp(np.arange(0, 256, 3), [k[1] for k in m], [k[0] for k in m]), m[-1][0] + .1), a, -31, .1)
    near.put(ratchet(np.linspace(0, .9, 39), 1.), a + A["110"]["big"], -26, 0); near.put(clunk(60, .9, .5), a + A["110"]["big"] + .95, -20)

    a, b = S["112"]                                           # the sun: a low breath that is simply not there any more
    out = a + (6.35 - A["112"]["in"]) / A["112"]["speed"]; d = out - a; t = T(d)
    r = np.stack([lp(nz(d), 110) + .10 * bp(nz(d), 200, 700) for _ in range(2)], 1) * np.interp(t, [0, 1.2, d - .5, d], [.0, .8, 1., 0])[:, None]
    dry.put(r, a, -18)

    def pins(at, g, k=10, d=.30, pan=0.):
        for i in range(k): near.put(tick(.9 + .04 * (i % 3)), at + d * i / k, g + rng.uniform(-2, 1), pan)
    def turn(at, g, pan=0.):
        near.put(slide(.14, 400, 2500), at, g - 12, pan); near.put(clunk(104, .9, 1.4), at + .20, g, pan)
    a, b = S["113"]; pins(a + A["113"]["in"], -27, 10, .55); turn(a + A["113"]["turn"], -17)
    a, b = S["114"]
    for i, q in enumerate(A["114"]["tries"]): near.put(tick(.75), a + q, -26 - min(i * .25, 5), -.2); near.put(slide(.05, 1500, 6000), a + q - .03, -35, -.2)
    pins(a + A["114"]["check"] + .05, -28, 10, .36, .2); turn(a + A["114"]["check"] + .55, -18, .2)
    a, b = S["115"]
    for i, q in enumerate(A["115"]["at"]): near.put(thump(96), a + q, -25, (i % 3 - 1) * .5)
    near.put(slide(1.7, 200, 2600), a + A["115"]["out"], -32)

    c = S["116"][0]; a, b = c, S["116b"][1]; q = A["116"]     # a burin in copper
    def cut_(at, d, g=-33, p=0.): near.put(bp(nz(d), 2200, 7000) * (.6 + .4 * np.sin(2 * np.pi * 57 * T(d))) * np.sin(np.pi * np.clip(T(d) / d, 0, 1)) ** .4, at, g, p)
    cut_(c + q["p"], .9); [cut_(c + q["items_p"] + .45 * i, .35, -36) for i in range(3)]; cut_(c + q["np"], 1.2, -32); [cut_(c + q["items_np"] + .42 * i, .34, -36, .2) for i in range(4)]
    a, b = S["116c"]; q = A["116c"]; near.put(clunk(74, .8, .9), a + .03, -22, -.2); near.put(clunk(82, .7, .9), a + .20, -25, .2); d = q["stop"] - q["close"]; near.put(fade(bp(nz(d), 60, 260) * (1 + .4 * np.sin(2 * np.pi * 9 * T(d))), .6, .1), a + q["close"], -33)       # two stage lamps, and an iris
    a, b = S["117"]; near.put(thump(82), a + A["117"]["yes"], -17, -.5); near.put(thump(76), a + A["117"]["no"], -17, .5)

    def sew(a, b, g=-36):                                     # needle and thread
        for q in np.arange(a, b, .34): near.put(bp(nz(.16), 700, 3200) * np.sin(np.pi * T(.16) / .16), q, g, rng.uniform(-.3, .3))
    def run(a, b, g=-30):                                     # a length of it, pulled through cloth
        d = b - a; t = T(d); near.put(bp(nz(d), 500, 3000) * (.55 + .45 * np.sin(2 * np.pi * (14 * t + 3.2 * t * t / 2))) * np.interp(t, [0, .2 * d, d - .08, d], [0, .8, 1, 0]), a, g)
    w = A["118"]; a = S["118"][0]; [sew(a + max(q, 0), a + q + 1.0) for q in w["at"]]; [run(a + w["join"] + .36 * i, a + w["join"] + .36 * i + .36, -32) for i in range(3)]
    a = S["118b"][0]; [(run(a + p, a + q, -31), near.put(tick(.6), a + q, -26, .2)) for p, q in A["118b"]["at"]]; near.put(fade(lp(nz(1.9), 700), .3, .5), a + A["118b"]["grow"], -33)
    a = S["119"][0]; sew(a + A["119"]["fill"][0], a + A["119"]["fill"][1], -34); a, w = S["119b"][0], A["119b"]
    for q in w["again"]: near.put(tick(.6), a + q + .5, -26, -.2); run(a + q, a + q + .5, -34)
    for p, q in w["at"]: run(a + p, a + q, -30)
    near.put(tick(.6), a + w["at"][2][1], -24, .3)

    a, b = S["120"]; t = T(b - a)                              # one fan, close
    y = sum(np.sin(2 * np.pi * f * t + p) / k for f, p, k in ((118, 0, 1), (236, 1, 2), (354, 2, 3), (121, 0, 2))) + .5 * bp(nz(b - a), 250, 2600)
    hall.put(fade(y, .02, .02), a, -27)
    a, b = S["121"]; s0, s1 = A["121"]["from"], A["121"]["stop"]
    for i in range(8): near.put(ring(3300 + 60 * i, .12), a + s0 + (s1 - s0) * i / 8, -30, -.6 + .15 * i)
    near.put(ring(3000, .28), a + s1, -21, .6)
    for i in range(9): near.put(ring(2900, .06), a + s1 + .10 * (1 - .82 ** i) / .18, -27 - 1.6 * i, .6)
    a, b = S["122"]; go = a + A["122"]["go"]
    near.put(ratchet(np.arange(0, d4 := 2 ** 32 / 1e9, 1 / 30.), d4), go, -15); turn(go + d4, -10)
    o = go + d4 + A["122"]["open"]; near.put(modes([171, 263, 398, 611], [1, .7, .5, .3], [.3, .2, .2, .1], .8) * (1 + np.sin(2 * np.pi * 31 * T(.8))), o, -27); dry.put(fade(np.stack([bp(nz(b - o), 200, 2400)] * 2, 1), min(.5, .8 * (b - o)), .02), o, -32)
    a, b = S["123"]
    for q in A["123"]["days"]:
        for k in (0, .16): near.put(slide(.13, 1300, 6000), a + q + k, -28, -.2)
    a = S["116d"][0]; [near.put(bp(nz(.09), 1500, 6000) * np.sin(np.pi * T(.09) / .09), a + A["116d"]["check"] + .10 * i, -31, .5) for i in range(9)]; near.put(fade(bp(nz(1.1), 700, 3200) * (.5 + .5 * np.sin(2 * np.pi * 5 * T(1.1))), .1, .2), a + A["116d"]["find"], -36, -.1)      # nine ticks of a pencil, and a rubber
    near.put(thump(88), S["124"][0] + .12, -20)
    a = S["124b"][0]; g = A["124b"]["guess"]; near.put(ratchet(np.linspace(0, g[1] - g[0], 46), g[1] - g[0] + .1), a + g[0], -28, .1)
    for i, q in enumerate(A["124c"]["at"][1:]): near.put(thump(88), S["124c"][0] + q, -20, .3 - .5 * i)
    a, b = S["125"]; near.put(tick(.55), a + A["125"]["out"], -19, .4)

    a, b = des, cut.end / 30                                  # wind: two slow gusts, never the same in both ears
    t = T(b - a); w = []
    for k in range(2):
        g = .55 + .25 * np.sin(2 * np.pi * .11 * t + k) + .20 * np.sin(2 * np.pi * .043 * t + 2 * k)
        w.append((lp(hp(nz(b - a), 70), 380) + .16 * bp(nz(b - a), 500, 1100) * g) * g)
    dry.put(fade(np.stack(w, 1), 2., 2.2), a, -20)
    def spade(at, g, p):
        near.put(bp(nz(.30), 700, 5200) * np.exp(-((T(.30) - .10) / .07) ** 2), at, g, p); near.put(bp(nz(.35), 400, 3000) * np.exp(-T(.35) / .10), at + .75, g - 5, p)
    a = S["131"][0]
    near.put(clunk(70, .7, .8), S["129"][0] + .02, -24)
    for q in (.3, .85): near.put(lp(add(nz(.12) * np.exp(-T(.12) / .02), np.sin(2 * np.pi * 95 * T(.12)) * np.exp(-T(.12) / .03)), 900), a + q, -29, .1)
    a, b = S["132"]; t = T(1.9); dry.put(fade(bp(nz(1.9), 300, 1500) + .8 * lp(nz(1.9), 160), .4, .5), a, -31, -.3)       # tyres turning on gravel
    a = S["134"][0]; spade(a + .9, -30, .3); spade(a + 2.5, -33, .3)
    return stage(cut, n, dry=dry, near=near, hall=hall)
