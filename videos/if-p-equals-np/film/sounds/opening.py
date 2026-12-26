"""The cold open by ear: a laptop at night, a hall of fans, a register, then paper and steel. All of it arithmetic."""
import numpy as np
from sound import R, T, Bus, add, bp, clunk, db, fade, hp, key, late, lp, modes, nz, ratchet, rng, stage


def effects(cut, n):
    from shots.screen import TEXT, strokes
    S = {s["id"]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}
    args = {s["id"]: s.get("args", {}) for s in cut.shots}
    dry, near, hall = Bus(n), Bus(n), Bus(n)

    # a room, very quiet, until the city takes it away: silence should be a place, except once
    t_off = S["25b-city"][0] + args["25b-city"]["out"][1]
    air = np.stack([lp(hp(nz(t_off), 60), 420) for _ in range(2)], 1)
    dry.x[:len(air)] += fade(air / air.std() * db(-53), 1.5, .8)

    # keys
    a = args["01-date"]["type_at"]
    for i, c in enumerate("JULY 2022"):
        near.put(key(c == " "), a + i * .11 + (.10 if i > 4 else 0), -15 + rng.uniform(-3, 1), .05)
    t0 = S["02-note-a"][0] + args["02-note-a"]["keys"]
    for q, c in zip(strokes(0.), TEXT):
        near.put(key(c in " \n"), t0 + q, -14 + rng.uniform(-4, 1), rng.uniform(-.15, .2))

    # paper wind over the ledger
    a, b = S["05-ledger"]
    d = b - a + .5
    w = bp(nz(d), 180, 1400) * (.6 + .4 * np.sin(2 * np.pi * .23 * T(d) + 1) * np.sin(2 * np.pi * .61 * T(d)))
    dry.put(fade(w, 1.2, .5), a, -34, -.2)
    for q in (1.2, 2.3, 3.9):                                # a sheet lifts
        f = bp(nz(.35), 900, 6000) * np.exp(-((T(.35) - .12) / .05) ** 2) * (1 + .8 * np.sin(2 * np.pi * 47 * T(.35)))
        near.put(f, a + q, -34 + rng.uniform(-2, 2), rng.uniform(-.6, .6))

    # the hat is put down, softly, a little after we see it
    a, b = S["06-hat"]
    near.put(add(lp(nz(.25), 500) * np.exp(-T(.25) / .03), .4 * np.sin(2 * np.pi * 88 * T(.25)) * np.exp(-T(.25) / .05)), a + .10, -30, -.2)

    # 127,000 of something, very small
    a, b = S["08-field"]
    d = b - a
    g = np.zeros(int((d + .2) * R))
    for q in rng.uniform(0, d, 900):
        k = np.sin(2 * np.pi * rng.uniform(2600, 7800) * T(.02)) * np.exp(-T(.02) / .004)
        i = int(q * R)
        g[i:i + len(k)] += k[:len(g) - i] * rng.random() ** 3
    dry.put(fade(g, .8, .2), a, -35, .1)
    c = args["08-field"]; d = c["gone"] - c["cut"] + .4        # and then they go: one long breath out, left to right
    k = np.linspace(0, 1, len(T(d)))
    sw = (bp(nz(d), 900, 4600) * k ** 1.5 * (1 - k) ** .7 + .7 * bp(nz(d), 200, 900) * k * (1 - k))
    dry.put(np.stack([sw * np.cos(k * np.pi / 2), sw * np.sin(k * np.pi / 2)], 1), a + c["cut"], -25)

    # the hall: four hundred small fans
    def fans(d, down=None):
        t = T(d)
        s = np.ones(len(t)) if down is None else np.interp(t, [0, down[0], down[1], d], [1, 1, .16, .10])
        y = np.zeros((len(t), 2))
        for i in range(26):
            f = rng.uniform(205, 262) * (1 + (i % 3 == 0))
            p = 2 * np.pi * np.cumsum(f * s * (1 + .002 * np.sin(2 * np.pi * rng.uniform(.1, .5) * t))) / R
            v = (np.sin(p) + .4 * np.sin(2 * p) + .2 * np.sin(3 * p)) * s ** 1.6
            c = rng.uniform(0, 1)
            y += np.stack([v * c, v * (1 - c)], 1) / 26
        r = np.stack([bp(nz(d), 250, 3800) for _ in range(2)], 1)
        return y * .55 + r / r.std() * .30 * (s ** 2)[:, None]
    a, b = S["09-hall"]
    hall.put(fade(fans(b - a), .02, .03), a, -22)
    a, b = S["12-hall-dark"]
    o = [args["12-hall-dark"]["dark"] - .25, args["12-hall-dark"]["dark"] + .5]
    hall.put(fade(fans(b - a, (o[0], min(o[1] + .7, b - a - .05))), .02, .02), a, -22)
    for i, q in enumerate(np.linspace(o[0], o[1], 4)):        # breakers, down the row
        hall.put(clunk(82, .6, .8), a + q, -27 - i * .8, -.7 + i * .22)

    # the register: ticks that become a whirr, then the last wheels home
    a, _ = S["11-sum"]
    run = args["11-sum"]["run"]
    u = np.linspace(0, 1, 4000)
    v = (1 - (1 - u) ** 2.2) * 150
    teeth = np.interp(np.arange(1, 150), v, u) * run
    near.put(ratchet(teeth, run), a + .02, -19, .1)
    near.put(lp(clunk(74, .8, .4), 900), a - .32, -27, -.3)    # its clutch, in the dark, before we see it
    near.put(fade(bp(nz(run), 500, 2600) * (1 - np.linspace(0, 1, len(T(run))) ** 3), .1, .15), a, -34, .3)
    near.put(clunk(96, .8, 1.2), a + run, -17, -.35)
    near.put(late(modes([2093, 5650], [1, .3], [.5, .2], 1.6), .0), a + run + .02, -33, -.2)

    # the carrier goes
    a, b = S["13-static"]
    d = b - a
    s = np.stack([hp(nz(d), 300) for _ in range(2)], 1) * (.5 + .5 * (rng.random(int(d * 30) + 2).repeat(1600)[:len(T(d))] > .3))[:, None]
    s = s + .5 * np.sin(2 * np.pi * 120 * T(d))[:, None]
    dry.put(fade(s, .002, .008), a, -10.5)
    near.put(clunk(62, 1.1, .4), S["14-february"][0] + .09, -14, -.1)

    # chalk
    a, b = S["15-school"]
    for q, l in ((-.45, .16), (-.18, .10), (.35, .16), (.62, .10), (.85, .22), (1.55, .13), (1.8, .28), (2.5, .12)):
        c = bp(nz(l), 1900, 6500) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 34 * T(l)))) * np.sin(np.pi * T(l) / l) ** .6
        near.put(add(c, .5 * modes([1450], [1], [.01], .04)), a + q, -34, .3)

    # a room full of typewriters, next door
    a, b = S["16-arlington"][0], S["18-towers"][1]
    for ty in range(5):
        q, f, p = a + rng.uniform(0, .5), rng.uniform(.85, 1.15), rng.uniform(-.8, .8)
        while q < b - .1:
            t = T(.09)
            k = add(modes([620 * f, 1480 * f, 2700 * f], [1, .7, .4], [.016, .009, .006], .09), .6 * bp(nz(.02), 800, 5000) * np.exp(-T(.02) / .002))
            hall.put(lp(k, 2600), q, -33 + rng.uniform(-5, 1), p)
            q += rng.choice([.10, .12, .15, .19, .5], p=[.3, .3, .2, .12, .08]) * rng.uniform(.9, 1.1)
    a, b = S["21-years"]
    dry.put(fade(bp(nz(b - a), 90, 500), .4, .2), a, -40)

    a, b = S["20-friend"]                                    # a wall outside: wind, and one car a long way off
    t = T(b - a); dry.put(fade(np.stack([bp(nz(b - a), 120, 700) * (.6 + .4 * np.sin(1.3 * t + p)) for p in (0, 1.4)], 1), .3, .4), a, -33)

    # the drawer: runners, a jam, a second push, home
    a, _ = S["22-drawer"]
    def runners(l):
        t = T(l)
        return (bp(nz(l), 160, 1500) * (1 + .7 * np.sin(2 * np.pi * 43 * t)) + .3 * modes([233, 391, 640], [1, .7, .5], [1, 1, 1], l) * (1 + np.sin(2 * np.pi * 43 * t))) * np.sin(np.pi * t / l) ** .5
    P = args["22-drawer"]["pushes"]
    near.put(runners(.32), a + P[0][0], -21, .05)
    hall.put(clunk(88, .9, .8), a + P[0][0] + .28, -16, .05)
    near.put(bp(nz(.25), 700, 4000) * np.exp(-T(.25) / .07), a + P[0][0] + .30, -31, .05)     # paper giving
    near.put(runners(.32), a + P[1][0], -19, .05)
    hall.put(clunk(58, 1.3, 1.2), a + P[1][0] + .29, -11.5, .05)
    near.put(modes([1720, 2680], [1, .6], [.03, .02], .15), a + P[1][0] + .37, -26, .1)

    # the light table, and its switch
    a, b = (S["23-pad"][0], S["23b-pad-close"][1])
    off = S["23b-pad-close"][0] - a + args["23b-pad-close"]["light"][-1][0]
    t = T(off)
    dry.put(fade(np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t) + .15 * np.sin(2 * np.pi * 1080 * t) + .02 * nz(off), .05, .01), a, -39)
    near.put(add(modes([1650, 2900], [1, .6], [.012, .008], .08), .6 * np.sin(2 * np.pi * 190 * T(.08)) * np.exp(-T(.08) / .015)), a + off, -22, .25)

    # two rooms: one in each ear
    a, b = S["24-split"]
    d = b - a
    dry.put(fade(bp(nz(d), 180, 1200), .05, .05), a, -36, -.95)
    dry.put(fade(add(bp(nz(d), 70, 300), .02 * np.sin(2 * np.pi * 60 * T(d))), .05, .05), a, -33, .95)

    # the city: a long way off, then switched off
    a = S["25-homes"][0]
    o = [x + S["25b-city"][0] - a for x in args["25b-city"]["out"]]
    d = o[1] + .05
    t = T(d)
    e = np.interp(t, [0, .8, o[0], o[1] - .35, o[1]], [0, 1, 1, .35, 0])
    c = np.stack([lp(hp(nz(d), 45), 340) + .10 * bp(nz(d), 500, 1500) for _ in range(2)], 1) + (.10 * np.sin(2 * np.pi * 50 * t) + .06 * np.sin(2 * np.pi * 100 * t))[:, None]
    dry.put(c * e[:, None], a, -27)
    for i, u in enumerate(np.linspace(.12, 1, 9) ** .6):      # far breakers, closer together
        dry.put(lp(clunk(54 - i, 1.2, .3), 420), a + o[0] + u * (o[1] - o[0]), -25 + i * .7, rng.uniform(-.7, .7))

    # the title: a tube catches, and one low note that does not grow
    a, b = S["26-title"]
    up = args["26-title"]["up"]
    for q in (0, .45):
        near.put(modes([3100, 4700], [1, .5], [.012, .008], .06), a + up + q, -34, .1)
    t = T(b - a - up)
    lo = sum(A * np.sin(2 * np.pi * f * t + p) for f, A, p in ((41.2, 1, 0), (61.7, .55, 1), (82.4, .5, 2), (123.5, .16, 3), (164.8, .10, 1)))
    dry.put(fade(lo * np.exp(-t / 5.), .06, 1.2), a + up, -17)
    out = stage(cut, n, dry=dry, near=near, hall=hall)
    q0, q1 = int((S["25-homes"][0] + o[1] + .25) * R), int(S["26-title"][0] * R)
    n0 = int(.25 * R)
    out[q0 - n0:q0] *= np.linspace(1, 0, n0)[:, None]
    out[q0:q1] = 0                                           # the one real silence
    return out


