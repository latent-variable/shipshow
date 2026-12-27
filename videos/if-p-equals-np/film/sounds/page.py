"""Section 2 by ear, third cut: a room at night, paper, a pen, one press, one fire, one clay tablet. All of it arithmetic.
Left silent on purpose: 101 after the lamp has been dragged, 122b (a shadow makes no noise), and the test film."""
import numpy as np
from sound import R, T, Bus, add, bp, clunk, db, fade, hp, lp, modes, nz, rng, stage


def tick(f=1.):
    return add(modes([1900 * f, 3300 * f], [1, .5], [.006, .004], .04), .4 * bp(nz(.02), 1200, 6000) * np.exp(-T(.02) / .002))


def paper(d, a=900, b=6500):
    """A sheet moving over wood: grit that comes and goes."""
    t = T(d); g = np.abs(lp(nz(d), 24)); return bp(nz(d), a, b) * np.sin(np.pi * t / d) ** .6 * (.35 + g / g.max())


def pen(d):
    t = T(d); return bp(nz(d), 1600, 5200) * np.clip(np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(5 * t)), 0, 1) ** .5


def typebar():
    return add(clunk(150, .5, .5)[:int(.25 * R)] * np.exp(-T(.25) / .05), 1.2 * bp(nz(.03), 900, 6500) * np.exp(-T(.03) / .004))


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}
    A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}
    dry, near, hall = Bus(n), Bus(n), Bus(n)

    q0, q1 = S["121"][0], S["121b"][1]                        # the room, everywhere but behind the test film
    t = T(n / R); air = np.stack([lp(hp(nz(n / R + .01)[:len(t)], 50), 300) for _ in range(2)], 1); air *= db(-50) / air.std()
    hum = db(-56) * (np.sin(2 * np.pi * 120 * t) + .4 * np.sin(2 * np.pi * 240 * t))[:, None]
    e = np.interp(t, [0, 2, q0 - .02, q0 + .02, q1 - .02, q1 + .6, S["127"][0] + A["127"]["off"], S["127"][0] + A["127"]["off"] + .03, n / R], [0, 1, 1, 0, 0, 1, 1, .5, 0])[:, None]
    dry.x[:len(t)] += ((air + hum) * e)[:len(dry.x)]

    near.put(paper(5.2, 200, 1500), .6, -37, -.3)             # a lamp dragged along a table
    for k in ("116",):
        a = S[k][0] + A[k]["at"]; r = 8.5
        for i, c in enumerate(A[k]["text"]):
            if c != " ": near.put(typebar(), a + (i + 1) / r, -22 + rng.uniform(-1.5, 1), .1)
    near.put(paper(1.1), S["102"][0] + A["102"]["tear"], -25, .3); near.put(paper(1.2, 1500, 8000), S["102"][0] + A["102"]["tear"] + .8, -28, -.2)

    a, b = S["101b"]; t = T(b - a); dry.put(fade(np.stack([lp(hp(nz(b - a), 90), 520) * (.7 + .3 * np.sin(2.2 * t + p)) for p in (0, 1.3)], 1), .02, .25), a, -27)       # wind in a street
    a, w = S["103"][0], A["103"]                              # a wet fingertip on cold glass
    def rub(at, d, g): t = T(d); near.put(fade((np.sin(2 * np.pi * (760 * t + 26 * np.sin(17 * t))) * .35 + bp(nz(d), 500, 2600)) * np.clip(np.sin(2 * np.pi * 4.2 * t), 0, 1) ** .7, .02, .05), at, g, -.1)
    rub(a + w["letters"], 1.0, -33); [rub(a + w[k], 1.05, -34) for k in ("nums", "page", "sum")]
    for i, k in enumerate(("104", "104b", "104c")): near.put(bp(nz(.55), 250, 2600) * (.5 + .5 * np.sin(2 * np.pi * 21 * T(.55))) * np.sin(np.pi * T(.55) / .55) ** .5, S[k][0] + .05, -25, (i - 1) * .3)    # a loaded brush
    for k in ("105",):
        for i, q in enumerate(A[k]["at"]): near.put(tick(.5), S[k][0] + q, -25, (i - 1) * .5)      # a lamp switched on
    near.put(paper(.9), S["105"][0] + A["105"]["away"], -26, 0)
    a = S["106"][0]; [near.put(clunk(150, .5, .5)[:int(.1 * R)] * np.exp(-T(.1) / .02), a + .03 + q, -28, -.3) for q in (0, .16, .32, .48, .60, .72, .9)]
    for q in (0, .11): near.put(bp(nz(.09), 1800, 9000) * np.exp(-T(.09) / .02), a + A["106"]["take"] - .12 + q, -21, .1)      # scissors

    for i, (q, _) in enumerate(A["107"]["stops"][1:]):        # the same soft click as the right key in part one, every time
        near.put(paper(.24, 500, 3000), S["107"][0] + q, -33); near.put(clunk(104, .9, 1.4), S["107"][0] + q + .25, -21)
    for q in A["108"]["turns"]: near.put(paper(.22, 1500, 7500), S["108"][0] + q - .08, -28, rng.uniform(-.3, .3)); near.put(clunk(104, .6, .8), S["108"][0] + q + .06, -27)

    a, b = S["109"]; hall.put(lp(clunk(58, 1., .15), 600), a + .4, -30, .3); hall.put(lp(clunk(58, 1., .15), 600), a + 1.3, -32, .25)
    a, b = S["110"]; d = b - a; t = T(d)                      # the page
    y = lp(nz(d), 420) * (.6 + .4 * np.sin(2 * np.pi * 5.3 * t) * np.sin(2 * np.pi * 1.7 * t)); y /= np.abs(y).max()
    for q in np.sort(rng.uniform(.1, d - .2, 70)): i = int(q * R); k = bp(nz(.006), 1200, 9000); y[i:i + len(k)] += k / np.abs(k).max() * rng.uniform(.1, .7)
    near.put(fade(y, .08, .06), a, -23, .1)

    a, b = S["111"]                                           # a hall full of presses, then one page, and one page
    def press(a, d, g, p=0.):
        for i, q in enumerate(np.arange(.05, d - .15, .42)): hall.put(clunk(48, 1.2, .5), a + q, g, p + .2 * (-1) ** i); near.put(paper(.2, 300, 2200), a + q + .2, g - 14, p)
        t = T(d); hall.put(fade(lp(nz(d), 170) * (.7 + .3 * np.sin(2 * np.pi * 2.38 * t)), .05, .1), a, g - 8)
    press(a, b - a, -17)
    for i, q in enumerate((.70, 1.75)): p = (-.2, .3)[i]; near.put(paper(.35, 300, 3000), S["111b"][0] + q - .3, -27, p); near.put(clunk(64, .9, .4), S["111b"][0] + q, -17, p)
    a, b = S["112"]; press(a, b - a, -36)
    a = S["112b"][0]; near.put(paper(.8, 200, 1500), a + .1, -34, .3); near.put(tick(.5), a + A["112b"]["dim"], -23, -.4)
    a, w = S["113"][0], A["113"]                              # glass sliding on glass; the threes meet and ring out
    ring = lambda f, d: modes([f, f * 2.76, f * 5.4], [1, .4, .15], [d, d * .5, d * .25], d * 4)
    for k in ("one", "two"): near.put(bp(nz(.9), 2200, 7500) * np.sin(np.pi * T(.9) / .9) ** .7, a + w[k], -34); near.put(ring(1320 if k == "one" else 990, .35), a + w[k] + .85, -29, .2)
    near.put(ring(1760, .2), a + w["less"], -33); near.put(ring(1155, .9), a + w["gone"] + 1.1, -22)
    for i, (q, _) in enumerate(A["114"]["guess"]): near.put(pen(.45), S["114"][0] + q, -33, -.1); [near.put(tick(.55), S["114"][0] + q + .55 + j / 30 * 1., -31, .1) for j in range(10)]
    near.put(clunk(104, .9, 1.4), S["114"][0] + A["114"]["guess"][1][0] + 1.0, -20)

    a, w = S["114b"][0], A["114b"]; near.put(paper(.5, 400, 2600), a, -34, -.2); near.put(paper(1.05), a + w["peel"], -25, .25); near.put(paper(.6, 300, 2400), a + w["shut"] + .05, -29, -.2)      # a sheet off; the cover coming over
    near.put(add(clunk(92, 1., .25)[:int(.4 * R)] * np.exp(-T(.4) / .08), .6 * bp(nz(.08), 200, 1600) * np.exp(-T(.08) / .016)), a + w["shut"] + .70, -17)                                                 # and shut
    a = S["114c"][0]; d = .32; t = T(d); y = np.sign(np.sin(2 * np.pi * np.cumsum(104 + 26 * t / d + 5 * np.sin(31 * t)) / R)) * .5 + .4 * nz(d); hall.put(fade(bp(y, 180, 1500), .02, .12), a, -28, -.5)     # one chair, and nobody in it
    a = S["114d"][0]
    for q, p in ((0, -.3), (.42, .35)): near.put(paper(.16, 700, 5200), a + max(0, q - .10), -31, p); near.put(add(lp(nz(.09), 1500) * np.exp(-T(.09) / .015), clunk(120, .4, .2)[:int(.09 * R)]), a + q, -24, p)      # a sheet laid down, and its twin
    a, w = S["114e"][0], A["114e"]; d = w["over"] - w["turn"]     # a fingertip on fired clay, and a small give in it for every column that turns into a number
    for q in np.sort(rng.uniform(0, max(.3, w["turn"]), 16)): near.put(tick(rng.uniform(1.2, 2.)), a + q, rng.uniform(-41, -36), rng.uniform(-.5, .5))
    near.put(bp(nz(.30), 500, 3200) * np.exp(-T(.30) / .07), a, -29, -.4)
    t = T(d); y = bp(nz(d), 450, 2600) * (.5 + .5 * np.sin(2 * np.pi * (3.2 * t + .5 * np.sin(2.1 * t))) ** 2) * np.sin(np.pi * t / d) ** .5; p = (t / d * 1.2 - .6 + 1) * np.pi / 4; near.put(np.stack([y * np.cos(p), y * np.sin(p)], 1), a + w["turn"], -33)
    e = np.linspace(0, 1, 2000); X = (-1.95 + 3.9 * e * e * (3 - 2 * e)) * .98                                            # where the light is, as the picture has it
    for g in range(3):
        for c in range(5): x = ((g - 1) * 450 + (c - 2) * 84) / 1524.7 * 3.337; near.put(add(modes([640, 1130, 1810], [1, .6, .3], [.010, .006, .004], .05), .5 * bp(nz(.02), 500, 3500) * np.exp(-T(.02) / .004)), a + w["turn"] + d * float(np.interp(x, X, e)), -30, x * .4)

    a, b = S["115"]; d = b - a; t = T(d); u = t / d           # leaves, then wind, then nearly nothing
    for lo, hi, g, e in ((1800, 5200, -38, np.clip(1.6 - 4 * u, 0, 1)), (250, 1500, -32, np.exp(-((u - .5) / .16) ** 2)), (120, 420, -30, np.clip(4 * u - 2.4, 0, 1))): near.put(fade(bp(nz(d), lo, hi) * (.65 + .35 * np.sin(3.1 * t)) * e, .3, .5), a, g)
    for q in (.06 * d, .50 * d): near.put(pen(.9), a + q, -36, -.3); near.put(paper(.3), a + q + 1.1, -34, -.3)      # a page a season
    a = S["115b"][0]; near.put(paper(.35), a + .05, -33, -.2); [near.put(pen(.6), a + q, -29, (-.3, .3)[i % 2]) for i, q in enumerate(A["115b"]["fill"])]      # one word at a time
    a, b = S["117"]; w = T(b - a); dry.put(fade(np.stack([bp(nz(b - a), 180, 700) * (.6 + .4 * np.sin(.9 * w + p)) for p in (0, 1.4)], 1), .3, .3), a, -36); near.put(pen(.6), a + 3.0, -42, .3)
    for q in A["118"]["turns"]: near.put(tick(.6), S["118"][0] + q, -31); near.put(clunk(170, .7, .5), S["118"][0] + q + .40, -26, rng.uniform(-.3, .3))
    near.put(paper(.5), S["119"][0] + .1, -29); near.put(paper(.7), S["119"][0] + A["119"]["light"][3][0] + .3, -33, .2)

    a = S["122"][0]; near.put(pen(1.5), a + .1, -35, -.1); c = a + 1.3
    for i in range(3): hall.put(lp(clunk(58, 1., .15), 600), c + .2 + .85 * i, -27 + 2 * i, .5 - .15 * i)          # three steps; the pen has stopped
    a = S["122c"][0]; near.put(paper(.5), a + .05, -32); [near.put(typebar(), a + q + i / 13, -25, .1) for (_, c, q) in A["122c"]["rows"] for i in range(len(c)) if c[i] != " "]
    a, b = S["123"]; press(a, b - a, -29)
    near.put(paper(1.1), S["123b"][0] + A["123b"]["tear"], -24, .2)
    hall.put(modes([61, 92, 143, 311], [1, .6, .4, .15], [.5, .4, .2, .1], 1.4), S["124"][0] + .1, -24, .1)
    a, b = S["125"]; hall.put(modes([1210, 1830, 2650], [1, .6, .3], [.10, .07, .05], .4), a + .05, -30); t = T(b - a); near.put(fade(np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t) + .3 * np.sin(2 * np.pi * 300 * t), .1, .02), a, -40)
    a = S["125b"][0] + A["125b"]["chair"]                     # chair legs on a stone floor
    for o, d in ((0, .7), (.95, .6)): t = T(d); y = np.sign(np.sin(2 * np.pi * (112 + 30 * t / d + 5 * np.sin(31 * t)) * t)) * .5 + .5 * nz(d); hall.put(fade(bp(y, 180, 1700), .04, .10), a + o, -20, .3)
    a, b = S["126"]; w = A["126"]                             # a relay a year
    for i in range(31): near.put(tick(1.1), a + w["go"] + (w["stop"] - w["go"]) * i / 30, -32 + (8 if i == 30 else 0), .1)
    near.put(tick(.5), S["127"][0] + A["127"]["off"], -16, .2)
    return stage(cut, n, dry=dry, near=near, hall=hall)
