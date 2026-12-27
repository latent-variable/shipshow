"""Section 3 by ear, third cut: three doors in a stone hall, and what is behind each. Relays, a nib, a real ball; a hall of programs; lanterns; a bolt.
Left silent on purpose: under 302a until the lock meets itself; 302f, a house with no clock; 311g once the chair has creaked; 317d after the bell; 317g from the gap in the shelf on; 319b after the tap; 320e after "week"; the end of 321b."""
from types import SimpleNamespace
import numpy as np
from shots.charcoal import marks
from sound import R, T, Bus, add, bp, clunk, fade, hp, late, lp, modes, nz, rng, stage


def tick(f=1.):
    return add(modes([1900 * f, 3300 * f], [1, .5], [.006, .004], .04), .4 * bp(nz(.02), 1200, 6000) * np.exp(-T(.02) / .002))


def ring(f, d):
    return modes([f, f * 2.76, f * 5.4], [1, .4, .15], [d, d * .5, d * .25], d * 4)


def hum(d, f=100, a=.3, b=.1):
    t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.3 for k in (1, 2, 3, 5)), a, b)


def door(d=1.5):
    t = T(d); f = 210 + 90 * np.sin(np.pi * t / d); return fade(np.sign(np.sin(2 * np.pi * np.cumsum(f) / R)) * (rng.random(len(t)) < .16) * .5 + .12 * bp(nz(d), 300, 1500), .1, .3)


def nib(d, dull=5200):
    """A steel nib: strokes in little bunches, a lift between the words."""
    t = T(d); s = np.clip(np.sin(2 * np.pi * 3.3 * t + 2 * np.sin(5 * t)), 0, 1) ** .5 * (np.sin(2 * np.pi * .62 * t + .6 + np.sin(1.1 * t)) > -.72); return bp(nz(d), 1500, dull) * lp(s, 60) + .25 * bp(nz(d), 260, 800) * lp(s, 60)


def scrape(d, a=900, b=5000):
    t = T(d); return bp(nz(d), a, b) * np.sin(np.pi * t / d) ** .5


def pluck(f, d=.35):
    """A string: its overtones die faster than it does."""
    return add(modes([f * k * (1 + .0004 * k * k) for k in range(1, 8)], [1 / k for k in range(1, 8)], [d / k ** .8 for k in range(1, 8)], d * 4) * np.minimum(1, T(d * 4) / .0015), .2 * bp(nz(.01), 1200, 5000))


def bell(f=880., d=1.5):
    return modes([f * .5, f, f * 1.19, f * 1.5, f * 2.0, f * 2.74], [.35, 1, .42, .25, .30, .12], [d * 1.3, d, d * .7, d * .6, d * .45, d * .2], d * 3.4) * np.minimum(1, T(d * 3.4) / .002)


def bird(f=3300, d=.13):
    t = T(d); return np.sin(2 * np.pi * (f * t - 900 / (2 * np.pi * 9) * np.cos(2 * np.pi * 9 * t))) * np.sin(np.pi * t / d)


def wide(d, f):
    return np.stack([f(d), f(d)], 1)


def programs(a, d):
    """Every machine in the hall clicks when its flap turns, exactly when the picture turns it, as loud as it is near. Stereo, and the time of the first."""
    from shots.programs import Shot
    v = a.get("speed", [[0, 9]]); tt = np.arange(0, d + 2, 1 / 60); phi = np.r_[0, np.cumsum(np.interp(tt, [q[0] for q in v], [q[1] for q in v]))[:-1] / 60] + a.get("phase", 0); me = SimpleNamespace(E=a["eye"], a=a); cam = np.array([Shot.path(me, t) for t in tt])
    r = np.random.default_rng(1936); kinds = [[(lambda k: k / np.abs(k).max())(lp(tick(r.uniform(.75, 1.2)), f)) for _ in range(12)] for f in (12000, 4200, 2000)]; y = np.zeros((int((d + .2) * R), 2)); first = []
    for side in (-1, 1):
        for row in range(-10, 16):
            for z in range(-110, 14):
                off = z - 1.7 * row + (0 if side > 0 else 17); p0, p1 = phi[0] + off, phi[-1] + off; Y = .20 + (row % 4 + .5) * .62 + (row // 4) * 2.86
                for m in range(int(np.ceil(p0 / 46)), int(np.floor(p1 / 46)) + 1):
                    if a.get("blank") and m < 0: continue
                    t = float(np.interp(m * 46 - off, phi, tt)); t = t + r.uniform(0, .02) if t > 6 else t
                    if t >= d: continue
                    c = cam[min(int(t * 60), len(cam) - 1)]; w = np.array([7. * side - c[0], Y - c[1], z + .5 - c[2]]); D = float(np.linalg.norm(w)); f = (c[3:] - c[:3]) / np.linalg.norm(c[3:] - c[:3]); right = np.array([-f[2], 0, f[0]]); pan = float(np.clip(w @ right / D, -.9, .9)); g = (1.4 / max(D, 1.2)) ** 1.15 * r.uniform(.7, 1)
                    if a.get("blank") and D > np.exp(np.interp(t, [v[1][0] - 1.2, v[1][0] + .6, v[2][0] + .8], np.log([1.55, 2.6, 130.]))): continue      # at first we hear only the one in front of us, then the next
                    if g < .012: continue
                    k = kinds[0 if D < 4 else 1 if D < 16 else 2][r.integers(12)]; i = int(t * R); q = min(len(k), len(y) - i); y[i:i + q, 0] += k[:q] * g * np.sqrt((1 - pan) / 2); y[i:i + q, 1] += k[:q] * g * np.sqrt((1 + pan) / 2)
                    if D < 2.6: first.append(t)
    return y[:int(d * R)], sorted(first)


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}; A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}; dry, near, hall = Bus(n), Bus(n), Bus(n)
    def air(k, g, f=400, a=.05, b=.08, low=0, to=None): p, q = S[k][0], S[to or k][1]; dry.put(fade(wide(q - p, lambda d: bp(nz(d), low, f) if low else lp(nz(d), f)), a, b), p, g)

    # ---- the hall, and the doors in it
    for k, i, g in (("301", None, 0), ("302g", None, 0), ("303", 0, -22), ("315", 1, -27), ("320", 2, -31)):
        a, b = S[k]; hall.put(fade(lp(nz(b - a), 260), .4 if k == "301" else .1, .1), a, -38)
        if i is not None:
            o = a + A[k]["open"][i]; near.put(tick(.55), o - .04, g - 2); hall.put(door(), o, g - 6, (-.4, 0, .4)[i]); d = b - o
            if i == 0: near.put(hum(d, 100, .7, .02), o, -29)
            if i == 1: near.put(lp(hum(d, 55, .7, .05), 400), o, -32)
    # ---- two locks and a third
    for q in A["302"]["at"]: near.put(clunk(120, .6, 1.2), S["302"][0] + q, -20); near.put(ring(1750, .12), S["302"][0] + q, -30)
    q = S["302a"][0] + A["302a"]["shut"]; near.put(add(tick(.62), .5 * modes([410, 980], [1, .5], [.030, .018], .15)), q, -23)

    # ---- the letter
    a, b = S["302b"]; w = A["302b"]["write"]; near.put(fade(lp(nib(min(w[1], b - a) - w[0]), 3000), .01, .1), a + w[0], -31, .15)
    a, b = S["302c"]; air("302c", -47, 260)
    d = 1.9; hall.put(fade(lp(bp(nz(d), 300, 1300) * (np.sin(2 * np.pi * 7.3 * T(d)) > .55), 1200), .6, .8), a + 1.6, -41, .7)
    a, b = S["302d"]; w = A["302d"]; dry.put(lp(hum(b - a, 60, .06, .05), 260), a, -45); r = np.random.default_rng(1950)
    for q in w["cards"]: near.put(scrape(.26, 700, 4200), a + q - .27, -33, .1); near.put(clunk(165, .4, .5)[:int(.16 * R)], a + q, -27, .1)
    for j, (q, yes) in enumerate(w["says"]):
        c = max(z for z in w["cards"] if z <= q); m = q - c - .08
        for u in np.sort(r.uniform(.06, max(m, .07), int(max(3, m * 17)))): near.put(tick(r.uniform(.45, .7)), a + c + u, -36 + r.uniform(-4, 1), r.uniform(-.6, .6))
        near.put(add(clunk(104 if yes else 78, .7, .9), .35 * ring(1240 if yes else 700, .05)), a + q, -20 if j == 0 else -24, -.3 if yes else .3)
    # ---- the tubes: a chord of thin whines, let go one at a time; one is left; then that
    a, b = S["302e"]; w = A["302e"]; end = [*np.linspace(w["out"] - .3, w["last"] - .25, 7)[::-1], w["last"]]
    for i, (f, e) in enumerate(zip([2467, 2791, 3132, 3518, 3947, 4410, 5230, 2210], end)): d = min(e, b - a) + (.35 if i == 7 else .10); d = min(d, b - a); t = T(d); near.put(fade(np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * (.3 + .07 * i) * t)) * (1 + .3 * np.sin(2 * np.pi * 50 * t)), .05, .33 if i == 7 else .09), a, -52 - .6 * (i % 3), -.7 + .2 * i)
    d = w["out"]; dry.put(fade(lp(hum(d, 50, .05, .4), 300), .02, .4), a, -40)
    air("302f", -50, 210, .02, .3)                            # a house, and the clock has stopped: nothing in it moves

    # ---- quick
    a, b = S["304"]; r = np.random.default_rng(256)           # discs, each with its own small click, thinning out to one
    for q in np.sort(r.uniform(0, 1, 420)) ** .85 * A["304"]["out"]: near.put(tick(r.uniform(.8, 1.5)), a + q, -34 + r.uniform(-5, 2), r.uniform(-.7, .7))
    near.put(tick(.8), a + A["304"]["out"] + .35, -21, -.5)
    a = S["305"][0]; t = T(.42); z = np.sin(2 * np.pi * 172 * t) * (.6 + .4 * np.sin(2 * np.pi * 29 * t)); near.put(fade(lp(z, 900), .01, .05), a + .05, -25, -.4)
    a = S["306"][0]; near.put(ring(880, .10), a + A["306"]["done"], -30); near.put(ring(1318, .14), a + A["306"]["done"] + .1, -30)
    # eight: frost, a bird, a car that is not his
    a, b = S["306b"]; air("306b", -46, 2400, .01, .02, 500); [hall.put(bird(f, .11), a + q, -31, .6) for q, f in ((.06, 3500), (.22, 3900), (.44, 3500))]; g = a + A["306b"]["go"]
    for q in (0, .52): t = T(.085); near.put(fade(np.sign(np.sin(2 * np.pi * 1480 * t)) * .4 + np.sin(2 * np.pi * 1975 * t), .003, .012), g + q, -21, .05)
    near.put(lp(clunk(140, .7, .9), 2600), g + .05, -26, .05)
    # nine: a cafe
    a, b = S["306c"]; w = A["306c"]; t = T(b - a); dry.put(fade(wide(b - a, lambda d: bp(nz(d), 220, 900) * (.6 + .4 * np.abs(lp(nz(d), 3)) / .02).clip(0, 2)), .01, .02), a, -41)
    d = w["tap"] - .15; near.put(fade(bp(nz(d), 2200, 6500) * (.7 + .3 * np.sin(2 * np.pi * 23 * T(d))) + .3 * bp(nz(d), 500, 900), .015, .35), a, -33, -.6); near.put(tick(.6), a + w["tap"], -28, .1); [near.put(ring(f, .16), a + w["ok"] + q, -23, .05) for q, f in ((0, 1046.5), (.12, 1568))]
    for q in np.arange(.18, 1.0, .045): near.put(tick(1.3), a + w["ok"] + q, -39, .1)
    # noon: insects; then a very good spring
    a, b = S["306d"]; g = a + A["306d"]["go"]; t = T(b - a); dry.put(fade(np.stack([bp(nz(b - a), 4300, 6800) * (.55 + .45 * np.sin(2 * np.pi * f * t)) * (.75 + .25 * np.sin(2 * np.pi * .4 * t + f)) for f in (37, 41)], 1), .008, .02), a, -40)
    t = T(.16); near.put(fade(np.sin(2 * np.pi * np.cumsum(1500 - 800 * t / .16) / R), .004, .04), g - .16, -29); near.put(add(clunk(150, .6, 1.), .6 * modes([940, 1410, 2380], [1, .6, .4], [.13, .09, .05], .5), .35 * late(scrape(.4, 700, 2600), .12)), g, -18, .05)
    # night: the windows, and a coin for each, as the picture lets them go
    a, b = S["306e"]; w = A["306e"]; d = b - a; t = T(d); e = np.interp(t, [0, w["go"], w["go"] + w["over"], d], [1, 1, .10, .04])[:, None]; dry.put(fade(wide(d, lambda d: lp(hp(nz(d), 45), 420) + .10 * bp(nz(d), 500, 1500)) * e, .02, .05), a, -31); r = np.random.default_rng(14)
    for i, q in enumerate(np.linspace(0, .5, 16)): near.put(ring(2350 + 130 * (i * 7 % 11), .11), a + w["go"] + w["over"] * q, -25 - .35 * i, -.5 + (i * 5 % 9) / 9)
    for o in np.sort(r.uniform(0, 1, 170)) ** (1 / 1.35): hall.put(lp(ring(r.uniform(2300, 4700), .05), 6500 - 3600 * o), a + w["go"] + w["over"] * o, -37 - 7 * o + r.uniform(-3, 1), .15 + .6 * o * r.uniform(.4, 1))

    # ---- the archive, the jars, the white hall, the blinds: as they were
    a, b = S["307"]; t = T(b - a); w = np.stack([lp(hp(nz(b - a), 70), 380) * (.7 + .3 * np.sin(.9 * t + p)) for p in (0, 1.5)], 1); dry.put(fade(w, .2, .3), a, -28)
    a = S["308"][0]; m0, m1 = A["308"]["mark"]; near.put(fade(bp(nz(m1 - m0), 1400, 5200) * (.7 + .3 * np.sin(2 * np.pi * 7 * T(m1 - m0))), .04, .05), a + m0, -34, .1)
    a, b = S["309b"]; [near.put(ring(q, .10), S["309"][0] + .25 + .8 * i, -36, -.4 + .25 * i) for i, q in enumerate((1420, 1580, 1370, 1660))]; dry.put(fade(lp(nz(b - a), 700) + .5 * hum(b - a, 120, .1, .1), .3, .03), a, -37)                                      # fans
    c = S["309c"][0]; off = lambda s: c + s - 2.62            # by the clip's own seconds
    hall.put(add(clunk(52, 1., .7), .5 * ring(980, .2)), off(2.78), -17)
    for i in range(46): q = 3.9 + 2.6 * (i / 46) ** .72; hall.put(clunk(66 + i * .7, 1., .7), off(q), -33.5 + 7 * i / 46, (-1) ** i * .6)
    for i in range(70): q = 6.6 + 1.6 * (i / 70) ** .8; hall.put(clunk(76 + i * .5, .8, .8), off(q), -33.5 + 4 * i / 70, rng.uniform(-.8, .8))
    d = S["309c"][1] - off(3.9); t = T(d); near.put(fade(hum(d, 100, .01, .01) * (t / d) ** 1.3 + .25 * lp(nz(d), 2200) * (t / d) ** 2, .1, .02), off(3.9), -17)
    a, b = S["310"]; dry.put(fade(lp(nz(b - a), 420), .3, .3), a, -40)
    for q in (0, .55, 1.0, 1.4, *np.sort(rng.uniform(1.7, 4.2, 26))): near.put(tick(.6), a + .02 + q, -24 if q < 1.5 else -31, rng.uniform(-.7, .7))

    # ---- honest work
    a, b = S["311b"]; air("311b", -42, 700, .05, .02, 110); near.put(add(clunk(190, .4, .4)[:int(.2 * R)], .6 * ring(740, .35)), a + .02, -26); [near.put(scrape(.45, 900, 3000), a + q, -36, .5) for q in (1.2, 1.9, 2.6)]
    from shots.routes import MOVES
    a, b = S["311c"]; w = A["311c"]; air("311c", -44, 900, .01, .02, 180); [hall.put(bird(f, .12), a + q, -34, -.6) for q, f in ((.05, 3000), (.24, 3400), (1.7, 3100))]; scale = [0, 2, 4, 7, 9]
    for i in range(len(MOVES)): near.put(pluck(147 * 2 ** ((scale[i % 5] + 12 * (i // 5)) / 12), .16), a + w["go"] + (w["over"] - w["go"]) * (i / len(MOVES)) ** .78, -28, -.6 + 1.2 * (i * 7 % 16) / 16)
    near.put(pluck(1174.7, .35), a + w["over"], -23)
    a, b = S["311d"]; w = A["311d"]; m = 91; r = np.random.default_rng(9)
    for i in range(0, m, 2): near.put(pluck(587.3 * 2 ** ((scale[r.integers(5)] + 12 * r.integers(0, 2)) / 12) * (1 + .03 * (1 - i / m) * r.uniform(-1, 1)), .07), a + w["go"] + i / m * w["over"] * .75, -31 + 3 * i / m, r.uniform(-.8, .8))
    near.put(add(*[pluck(f, .30) for f in (587.3, 880, 1174.7)]), a + w["over"], -25); near.put(tick(1.3), a + .01, -35)
    a, b = S["311"]; f = A["311"]["find"]                     # glass, a scale of it, and one that is right
    for i, q in enumerate(np.linspace(.1, f + .8, 34)): near.put(ring(392 * 2 ** (rng.choice([0, 2, 4, 7, 9, 12, 14, 16]) / 12) * (2 if i > 16 else 1), .22), a + q, -38 + 5 * i / 34, rng.uniform(-.8, .8))
    for i, k in enumerate((523.25, 659.25, 783.99, 1174.66)): hall.put(ring(k, .55), a + f + 1.05 + .03 * i, -33)
    # ---- dots, two lines that miss, the one that does not; then the ball itself, where the line said
    from shots.strobe import E, G
    a, b = S["311e"]; w = A["311e"]; d0, d1 = w["dots"]
    for i, u in enumerate(np.linspace(0, 1, 41) ** .8): near.put(tick(.8 + .5 * (i * 17 % 41) / 41), a + d0 + (d1 - d0) * u, -33, -.7 + 1.4 * (i * 17 % 41) / 41)
    for i, q in enumerate(w["tries"]): near.put(scrape(.42, 1100 + 900 * i, 4200 + 1500 * i), a + q, -36 + 3 * i, -.4 + .8 * i)
    near.put(fade(bp(nz(1.5), 1000, 3600), .1, .5), a + w["find"], -32); t1 = np.sqrt(2 * 690 / G); hits = [t1]
    while len(hits) < 7: hits.append(hits[-1] + 2 * t1 * E ** len(hits))
    for i, q in enumerate(hits):
        q = w["land"] + q - hits[3]
        if q < b - a - .02: near.put(add(np.sin(2 * np.pi * (150 + 60 * np.exp(-T(.2) / .01)) * T(.2)) * np.exp(-T(.2) / .035), .5 * modes([430, 910, 1650], [1, .6, .3], [.03, .02, .01], .15), .25 * tick(.5)), a + q, (-27, -27, -26, -19, -28, -31, -34)[i], -.75 + .4 * i if i < 4 else .6)
    a, b = S["311f"]; w = A["311f"]; near.put(fade(nib(w["stop"] - w["write"]), .01, .03), a + w["write"], -29, -.1); near.put(add(clunk(230, .3, .5)[:int(.14 * R)], .8 * tick(.6), late(.35 * tick(.7), .11)), a + w["stop"] + .85, -23, .3); near.put(fade(nib(w["end"] - w["stop"] - .95), .02, .08), a + w["stop"] + .95, -31, -.1)
    a, b = S["311g"]; q = a + A["311g"]["come"]; near.put(lp(hum(b - a, 120, .03, .05), 900), a, -43, .3); near.put(tick(.6), a + .02, -31, .3)
    t = T(.62); creak = fade(lp(np.sign(np.sin(2 * np.pi * np.cumsum(120 + 60 * t / .62) / R)) * (rng.random(len(t)) < .3), 2400), .06, .15); near.put(creak, q + .35, -26, .2); near.put(lp(clunk(88, 1., .2), 500), q + .62, -23, .2)
    a, b = S["312"]
    for i in range(44): near.put(add(tick(.7), .6 * ring(rng.uniform(900, 1500), .03)), a + A["312"]["go"] + .1 + i * .042 + rng.uniform(0, .05), -27, -.6 + 1.2 * i / 44)
    near.put(bp(nz(.9), 1100, 6500) * np.sin(np.pi * T(.9) / .9) ** 2, S["313"][0] + A["313"]["tear"] + .5, -31, .1)          # the page leaves the pad
    a, b = S["314"]
    for i in range(int((b - a) * 1.9)): near.put(add(clunk(105, .4, .3)[:int(.1 * R)], .5 * tick(.6)), a + .13 + i / 1.9, -26, (-1) ** i * .1); near.put(ring(2400, .02), a + .20 + i / 1.9, -42, .2)

    # ---- brass; then a sum with no end
    a, b = S["316"]
    for q in np.arange(.05, b - a, .125): near.put(tick(1.2), a + q, -36, -.4)
    for q in np.arange(.1, b - a, .5): near.put(tick(.7), a + q, -33, -.1)
    hall.put(add(clunk(46, 1.2, .8), late(.4 * ring(620, .3), .01)), a + A["316"]["click"], -15, .2)
    a = S["317"][0]; [near.put(add(clunk(150, .5, .8)[:int(.14 * R)], .4 * ring(1900, .05)), a + q[0], -24, -.2) for q in A["317"]["n"][1:]]; hall.put(clunk(60, 1., .5), a + A["317"]["age"], -21)
    a, b = S["317b"]; w = A["317b"]; d = b - a; t = T(d); u = np.clip((t - w["go"]) / (w["dur"] - w["go"]), 0, 1); z = np.log10(470) - 5 * (u * u * 1.35) / (.35 + u)      # how far back we are, from the picture's own sum
    s = nib(d, 6000); far = lp(s, 1500); k = np.clip((z - 1.0) / 1.6, 0, 1); near.put(fade(s * k + far / np.abs(far).max() * np.abs(s).max() * (1 - k) * .30, .01, .4), a + .02, -30, -.1)
    for lo, hi, f0, f1, g in ((.3, 2.6, 200, 900, -39), (-1.0, 1.2, 120, 420, -36), (-9, -.3, 40, 150, -33)): e = np.clip((2.67 - z) / .25, 0, 1) * np.clip((hi - z) / .7, 0, 1) * np.clip((z - lo) / .7, 0, 1); dry.put(fade(wide(d, lambda d: bp(nz(d), f0, f1)) * e[:, None], .05, .4), a, g)      # a street, a height, and what is above that

    # ---- the hall of programs. one tick; the next; a surf of them; one bell
    for k, g, bus in (("317c", -17, near), ("317d", -25, near), ("317e", -22, dry), ("317f", -29, near)):
        a, b = S[k]; y, _ = programs(A[k], b - a); t = np.arange(len(y)) / R
        if k == "317c": y = y * np.interp(t, [0, 6, 9, b - a], [1, 1, .8, .7])[:, None]                                   # the nearest are loud enough alone
        if k == "317d": q = A[k]["yes"]; y = y * np.interp(t, [0, q - .12, q + .10, b - a - .5, b - a], [1, 1, .10, .10, .16])[:, None]; hall.put(bell(), a + q, -24, .3)
        bus.put(fade(y, .004, .02), a, g)
    p, q = S["317c"][0], S["317e"][1]; dry.put(fade(wide(q - p, lambda d: lp(hp(nz(d), 40), 170)) * np.interp(T(q - p), [0, 4, 9, q - p], [.15, .3, 1, 1])[:, None], .3, .01), p, -39)      # the room's breath: it stops where he is gone
    a, b = S["317g"]; m = A["317g"]["near"]
    for i, q in enumerate(np.arange(.12, m + 3, 1.)): hall.put(lp(clunk(210 if i % 2 else 250, .25, .9)[:int(.12 * R)], 1300), a + q, -31 - 16 * max(0, (q - m + 2) / 5), .75)
    dry.put(fade(wide(m + 3, lambda d: lp(nz(d), 240)), .05, 3.), a, -45)

    # ---- the prize, a bank as usual, its sign
    a = S["318"][0]; near.put(ring(2093, .5), a + .5, -29); near.put(bp(nz(.4), 900, 5000) * np.sin(np.pi * T(.4) / .4), S["319"][0] + .2, -38); near.put(tick(.5), S["319"][0] + .55, -28); near.put(tick(.55), S["319"][0] + 1.7, -34); air("319", -41, 700, .02, .01, 90)
    a, b = S["319b"]; q = a + A["319b"]["turn"]; r = np.random.default_rng(3)
    for u in np.sort(r.uniform(0, .58, 15)): near.put(ring(r.uniform(3300, 5200), .018), q + u, -33 + r.uniform(-3, 0), r.uniform(-.2, .2))
    wood = lambda: add(modes([520, 1130, 1900], [1, .6, .3], [.035, .02, .01], .2), .4 * clunk(170, .5, .3)[:int(.15 * R)], .3 * ring(2650, .05)); near.put(wood(), q + .61, -21); near.put(wood(), q + 1.53, -32)

    # ---- a hundred and twenty-four lamps
    a, b = S["320b"]; w = A["320b"]; d = b - a; t = T(d); near.put(fade(np.stack([bp(nz(d), 140, 620) * (.55 + .30 * np.sin(2 * np.pi * .31 * t + p) + .15 * np.sin(2 * np.pi * .83 * t + 2 * p)) for p in (0, 1.7)], 1), .03, .15), a, -37); r = np.random.default_rng(124)
    for q in np.sort(r.uniform(0, .9, 46)): near.put(bp(nz(.05), 700, 3000) * np.exp(-T(.05) / .012), a + w["on"] + q, -30 + r.uniform(-4, 1), r.uniform(-.8, .8))
    near.put(fade(bp(nz(1.6), 180, 900) * np.sin(np.pi * T(1.6) / 1.6), .1, .3), a + w["split"], -27)
    t = T(1.9); br = lambda: (bp(nz(1.9), 350, 2600) + .5 * lp(nz(1.9), 300)) * np.minimum(1, t / .09) * np.interp(t, [0, .35, 1.5, 1.9], [1, .75, .12, 0]); near.put(np.stack([br(), br()], 1), a + w["out"], -13)      # one breath, and they are out

    # ---- a hundred pages, twenty bundles, everybody's pencil
    a, b = S["320c"]; w = A["320c"]; near.put(tick(.5), a + .01, -33)
    for i in range(100): near.put(add(bp(nz(.07), 500, 4200) * np.exp(-T(.07) / .010), .5 * np.sin(2 * np.pi * (95 + 9 * (i % 5)) * T(.09)) * np.exp(-T(.09) / .02)), a + w["from"] + (w["to"] - w["from"]) * (i / 99) ** .62 + .30, -24 - 5 * min(1, i / 12) if i < 99 else -16, -.6 + 1.2 * (i * 37 % 100) / 100 if i < 99 else 0)
    a, b = S["320d"]; p, q = A["320d"]["push"]; d = q - p; k = T(d) / d; near.put(fade(bp(nz(d), 160, 1500) * (1 - k) ** .6 * (1 + .25 * np.sin(2 * np.pi * 31 * T(d) * (1 - k / 2))), .03, .004), a + p, -20, -.1); near.put(lp(clunk(98, .8, .3), 900), a + q, -20, .1)
    a, b = S["320e"]; w = A["320e"]; y = np.zeros((int((b - a) * R), 2)); r = np.random.default_rng(30)
    for i in range(152): q = w["from"] + (w["to"] - w["from"]) * (i / 151) ** .55; l = r.uniform(.12, .24); f = r.uniform(.8, 1.3); k = bp(nz(l), 1300 * f, 4600 * f) * np.sin(np.pi * T(l) / l) ** .5 * (.6 + .4 * np.sin(2 * np.pi * 41 * T(l))); j = int(q * R); m = min(len(k), len(y) - j); pn = r.uniform(.1, .9); y[j:j + m] += (k[:m, None] * np.array([np.sqrt(1 - pn), np.sqrt(pn)])) * (1 if i else 1.6)
    j = int((w["to"] + .03) * R); y[j:] = 0; y[j - 480:j] *= np.linspace(1, 0, 480)[:, None]; near.put(y[:j], a, -25)

    # ---- the proof locked behind its own lock
    a, b = S["320f"]; w = A["320f"]; e = [k[0] for k in w["eye"]]; near.put(scrape(.42, 1100, 6500), a + .04, -30, -.2); air("320f", -46, 220, .3, .1)
    for i in range(4): near.put(tick(.42), a + e[2] - .62 + .15 * i, -30, .1)
    hall.put(add(clunk(82, .8, .8), .25 * ring(520, .16)), a + e[2], -21, .1)
    for i in range(9): hall.put(lp(add(clunk(88 + 4 * i, .8, .8), .2 * ring(560 + 30 * i, .12)), 3600 - 260 * i), a + w["family"] + .30 * (i * 5 / 8), -23 - 1.1 * i, (-1) ** i * (.2 + .07 * i))
    a = S["320g"][0]; pk = A["320g"]["pick"]; near.put(scrape(1.05, 1300, 6500) * (.5 + .5 * np.abs(lp(nz(1.05), 22)) / .03).clip(0, 2), a + pk[0] - 1.1, -31, .1)      # the page folds itself into a key; it goes in; the bolts come back
    for i in range(4): near.put(tick(.5 + .05 * i), a + pk[1] - .30 + .07 * i, -29, .1)
    hall.put(add(clunk(96, .8, .9), .3 * ring(610, .14)), a + pk[2], -18, .1)
    q = S["320h"][0] + A["320h"]["shut"]; near.put(scrape(.34, 160, 1400), q, -26); hall.put(add(clunk(47, 1.4, .9), .35 * ring(310, .45), late(.35 * clunk(66, .8, .6), .13)), q + .34, -10.5)                      # and the bolt goes home

    # ---- charcoal, and a door that has seen everything
    a = S["321"][0]
    def rub(at, d, g, f=1500): t = T(d); near.put(fade(bp(nz(d), f * .5, f * 3) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 4.6 * t))), .03, .06), at, g, .1)
    rub(a + .1, 1.2, -31); [rub(a + A["321"]["hard"] + .32 * i, .45, -30, 1100) for i in range(4)]; rub(a + A["321"]["yours"], .5, -31, 2100)
    a, b = S["321b"]; p, q = A["321b"]["rake"]; air("321b", -43, 280, .03, 1.2); L = q - p; t = T(1.0)
    hall.put(fade(lp(sum(np.sin(2 * np.pi * np.cumsum((172 - 34 * t) * k) / R) / k for k in (1, 2, 3, 4, 6)) + .5 * bp(nz(1.0), 900, 2600), 1800), .15, .3), a + p + .18 * L, -33, -.5)
    for i in range(3): hall.put(lp(add(clunk(120, .7, 1.), .6 * ring(830, .2)), 2200), a + p + .50 * L + .31 * i, -31 - i, .1)
    for i in range(3): hall.put(lp(scrape(.24, 1700, 5200) * (1 + np.sin(2 * np.pi * 90 * T(.24))), 3600), a + p + .78 * L + .29 * i, -35, .5)
    return stage(cut, n, 0, dry=dry, near=near, hall=hall)
