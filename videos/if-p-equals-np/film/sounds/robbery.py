"""The robbery by ear, and Intermission B. A house, a car, a ratchet, three falls, a plate, a wall being marked; then a room that will not stop clapping.
Left silent on purpose: 348 until the lever moves, and again between its two strokes; 353 has only the air of a phone line, with nobody in it; 357 before each fall, and everything after the plate;
359b when the picture finds its man; 361, a full breath. No heart, no sting, no voice."""
import numpy as np
from shots.charcoal import marks
from sound import R, T, Bus, add, bp, clunk, fade, key, late, lp, modes, nz, rng, stage


def tick(f=1.):
    return add(modes([1900 * f, 3300 * f], [1, .5], [.006, .004], .04), .4 * bp(nz(.02), 1200, 6000) * np.exp(-T(.02) / .002))


def ring(f, d):
    return modes([f, f * 2.76, f * 5.4], [1, .4, .15], [d, d * .5, d * .25], d * 4)


def hum(d, f=100, a=.3, b=.1):
    t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.3 for k in (1, 2, 3, 5)), a, b)


def claps(d, people, near=6):
    """Hands: every pair with its own pitch, its own pace, and no agreement."""
    y = np.zeros((int((d + .3) * R), 2))
    for i in range(people):
        f, v, p = rng.uniform(750, 1900), rng.uniform(3.4, 5.2), rng.uniform(-1, 1); g = (1. if i < near else .30) * rng.uniform(.6, 1); q = rng.uniform(0, .3); m = int(.05 * R); k = bp(nz(.05), f * .55, f * 2.1) * np.exp(-T(.05) / rng.uniform(.006, .012)); k /= np.abs(k).max()
        while q < d:
            j = int(q * R); s = g * rng.uniform(.5, 1); y[j:j + m, 0] += k * s * np.sqrt((1 - p) / 2); y[j:j + m, 1] += k * s * np.sqrt((1 + p) / 2); q += rng.normal(1 / v, .016)
    return y[:int(d * R)]


def wide(d, f):
    return np.stack([f(d), f(d)], 1)


def buzz():
    t = T(.42); return fade(lp(np.sin(2 * np.pi * 172 * t) * (.6 + .4 * np.sin(2 * np.pi * 29 * t)), 900), .01, .05)


def ease(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def chirp(f):
    t = T(.16); return fade(np.sin(2 * np.pi * (f * t + 900 * t ** 2 + 6 * np.sin(2 * np.pi * 24 * t))) * np.abs(np.sin(2 * np.pi * 12.5 * t)) ** 1.5, .01, .05)


def rain(d, a, b, a0=.1, b0=.1):
    return fade(wide(d, lambda q: bp(nz(q), a, b)), a0, b0)


def drops(bus, a, b, rate, gain, f=(900, 2600), low=False):
    """Single drops on something near: glass, or a sheet of steel."""
    for q in np.sort(rng.uniform(a, b - .06, int((b - a) * rate))):
        k = clunk(rng.uniform(130, 210), .8, .12)[:int(.09 * R)] if low else modes([rng.uniform(*f), rng.uniform(*f) * 2.3], [1, .3], [.007, .004], .05); bus.put(fade(k, 0, .02), q, gain + rng.uniform(-8, 0), rng.uniform(-.7, .7))


def boot(hard=1.):
    """A heel, then the sole."""
    h = lambda g: add(np.sin(2 * np.pi * 88 * T(.09)) * np.exp(-T(.09) / .022), .5 * hard * bp(nz(.05), 260, 1500) * np.exp(-T(.05) / .010)) * g
    return add(h(1.), late(h(.45), .075))


def stair(f=74.):
    """A man's weight on a board: a thud, and the board complains."""
    d = .22; t = T(d); c = np.sin(2 * np.pi * np.cumsum(230 + 60 * t / d + 14 * np.sin(2 * np.pi * 31 * t)) / R) * (rng.random(len(t)) < .3) * np.sin(np.pi * t / d) ** 2
    return add(clunk(f, 1.2, .10)[:int(.3 * R)], late(.35 * bp(c, 180, 1400), .05))


def teeth(at, f=1.):
    """A nylon pawl over nylon teeth: no ring in it at all, only edges."""
    y = np.zeros(int((max(at) + .1) * R))
    for q in at:
        g = rng.uniform(.96, 1.04) * f; k = add(modes([1500 * g, 4300 * g, 6900 * g], [.5, .8, .5], [.0022, .0016, .0011], .02), .9 * bp(nz(.008), 2600, 11000) * np.exp(-T(.008) / .0011)); i = int(q * R); y[i:i + len(k)] += k * rng.uniform(.7, 1)
    return y


def pull(n):
    """When each tooth goes by: the same three tugs the picture makes (robdraw.tie)."""
    u = np.linspace(0, .46, 4000); z = .22 * ease(u / .10) + .34 * ease((u - .16) / .10) + .44 * ease((u - .32) / .13); return np.interp((np.arange(n) + .5) / n, z, u)


def sand(d, a, b, thin=1.):
    """Grains down a shaft: the pitch goes down with them."""
    t = T(d); n = nz(d); k = 24; m = len(t) // k; y = np.zeros(len(t) + 4096)
    for i in range(k):                                       # a band that slides, made of short pieces that overlap
        j = i * m; L = min(2 * m, len(t) - j); f = a * (b / a) ** ((i + .5) / k); y[j:j + L] += bp(n[j:j + L], f * .55, min(f * 1.9, 15000)) * np.sin(np.pi * np.arange(L) / (2 * m)) ** 2
    g = np.repeat(rng.random(len(t) // 60 + 1) ** 3, 60)[:len(t)]; return y[:len(t)] * (.55 + .9 * g * thin)


def plate():
    """Half a ton that arrives and does not move again."""
    d = .55; t = T(d); x = np.sin(2 * np.pi * (46 * t + 30 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .11)
    return fade(add(x, .42 * modes([103, 171, 262, 407, 655, 1130, 1930], [1, .9, .7, .5, .35, .2, .12], [.11, .10, .08, .06, .045, .03, .02], d), .7 * bp(nz(.04), 200, 5200) * np.exp(-T(.04) / .005)), 0, .15)


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}; A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}; dry, near, hall = Bus(n), Bus(n), Bus(n)

    a, b = S["340"]; w = a + A["340"]["way"]                  # rain on a whole town; then a light goes on, and it is on one window
    dry.put(rain(w - a, 350, 2300, .8, .02), a, -39); near.put(add(tick(.55), late(.8 * tick(.75), .035), .5 * clunk(140, .6, .3)[:int(.1 * R)]), w, -23); dry.put(rain(b - w, 1100, 7000, .02, .03), w + .02, -36); drops(near, w + .1, b, 9, -34)
    a, b = S["341"]                                           # a sheet of steel with rain on it, and an engine nobody has switched off
    dry.put(rain(b - a, 160, 1500, .03, .04), a, -35); drops(near, a, b, 7, -34, low=True); t = T(b - a); e = sum(np.sin(2 * np.pi * 26.5 * k * t + k * k + .25 * np.sin(2 * np.pi * 1.7 * t)) / k for k in range(1, 7)); near.put(fade(lp(e * (1 + .12 * lp(nz(b - a), 6) * 20), 170), .05, .04), a, -34)
    a, b = S["342"]; q = A["342"]; near.put(lp(hum(b - a, 60, .05, .03), 420), a, -46); near.put(add(ring(1046.5, .16), late(.7 * ring(1396.9, .20), .09)), a + q["wake"], -30)
    [near.put(tick(.7), a + q["go"] + .16 * i, -33 + (i == 4) * 3, -.2 + .05 * i) for i in range(8) if q["go"] + .16 * i < b - a - .05]
    for k, lo, hi in (("343", 500, 5200), ("344", 420, 4300), ("345", 300, 3000)):       # the same car in the wet, three times, by the clip's own seconds; the last time it is nearly stopping
        a, b = S[k]; d = b - a - .05; s = A[k]["in"] + A[k]["speed"] * T(d); near_ = np.exp(-((s - 3.2) / 2.2) ** 2); p = np.clip((s - 3.3) / 3.2, -.8, .8); x = bp(nz(d), lo, hi) * (.8 + .2 * np.sin(2 * np.pi * 7 * s)) + .5 * lp(hum(d, 41 if k != "345" else 33, .01, .01), 160)
        near.put(fade(np.stack([x * near_ * np.sqrt((1 - p) / 2), x * near_ * np.sqrt((1 + p) / 2)], 1), .012, .012), a, -27)
    a, b = S["346"]; q = A["346"]                             # a till roll while the shadows come up; a board; a cloth
    near.put(fade(bp(nz(.55), 900, 5200) * (np.sin(2 * np.pi * 38 * T(.55)) > -.2), .01, .03), a + .10, -34, .5)
    near.put(add(clunk(128, .8, .10)[:int(.12 * R)], 1.1 * bp(nz(.05), 500, 5200) * np.exp(-T(.05) / .006), late(.35 * tick(.5), .03)), a + q["clip"], -19, .1)
    t = T(.34); near.put(add(bp(nz(.34), 260, 2600) * np.exp(-t / .07) * np.minimum(1, t / .012), late(.35 * bp(nz(.2), 1200, 5000) * np.sin(np.pi * T(.2) / .2), .10)), a + q["vest"] - .01, -22, -.2)
    a, b = S["347"]; m = A["347"]["map"]; at = lambda s: float(np.interp(s, [v[1] for v in m], [v[0] for v in m]))                       # a clock indoors; boots outside, two men out of step, until they stand still
    room_ = min(b - a - .55, m[1][0]); near.put(fade(wide(room_, lambda z: lp(nz(z), 240)), .05, .4), a, -47)
    for i, s in enumerate(np.arange(.25, room_ - .2, .5)): near.put(tick(.42 if i % 2 else .50), a + s, -35, -.5)
    for i, s in enumerate(np.arange(.42, 4.2, .56)): near.put(lp(boot(.6), 620), a + at(s), -29 + 1.1 * i, -.25); near.put(lp(boot(.6), 560), a + at(s + .23 + .02 * i), -30 + 1.1 * i, .25)
    a, b = S["348"]; t0, t1 = A["348"]["turn"]; d = t1 - t0   # nothing. then the lever goes down and stops; and then it goes the rest of the way
    def lever(z, low): t = T(z); g = np.sin(2 * np.pi * np.cumsum(low + 60 * t / z + 9 * np.sin(2 * np.pi * 23 * t)) / R); return fade(bp(np.sign(g) * (rng.random(len(t)) < .22), 350, 3400) * .5 + .30 * bp(nz(z), 700, 4200), .04, .05)
    near.put(lever(.30 * d, 310), a + t0, -27, -.1); near.put(add(tick(.6), .7 * clunk(170, .7, .5)[:int(.2 * R)]), a + t0 + .03, -20, -.1); near.put(add(tick(.8), .4 * ring(1210, .04)), a + t0 + .27 * d, -27, -.1)
    near.put(lever(.38 * d, 260), a + t0 + .62 * d, -25, -.1); near.put(add(clunk(118, 1., .8)[:int(.35 * R)], .8 * tick(.5), late(.7 * add(clunk(150, .7, .7)[:int(.2 * R)], tick(.7)), .055)), a + t0 + .93 * d, -14, -.05)
    a, b = S["349"]; p = A["349"]["pull"]                     # nylon, an inch away, in no room; the other pair further off
    raw = lambda y, at_, g: (lambda i, z: dry.x.__setitem__(slice(i, i + len(z)), dry.x[i:i + len(z)] + z[:, None]))(int(at_ * R), y / np.abs(y).max() * 10 ** (g / 20))
    raw(teeth(pull(58)), a + p[0], -11); near.put(lp(teeth(pull(52), .86), 4200), a + p[1], -15, -.35)
    a, b = S["350"]                                           # three men, one staircase
    for i, s in enumerate(np.arange(.06, b - a - .12, .27)): near.put(stair((74, 66, 82)[i % 3]), a + s + rng.uniform(-.03, .03) * (i > 0), -21 + (-2, 0, -3)[i % 3], (-.15, .1, 0)[i % 3])
    a, b = S["351"]; raw(add(modes([2100, 3900, 6400], [.6, .8, .4], [.004, .003, .002], .03), 1.2 * bp(nz(.02), 1800, 11000) * np.exp(-T(.02) / .0022), late(.5 * bp(nz(.03), 700, 5000) * np.exp(-T(.03) / .004), .045), .5 * clunk(190, .6, .1)[:int(.06 * R)]), a + A["351"]["snip"], -14)
    a, b = S["352"]; go = A["352"]["map"][1][0]               # a chair; hands arriving; then keys, slowly, one and then another
    near.put(lp(stair(96), 900), a + .08, -29, .3); near.put(fade(bp(nz(.35), 300, 1900) * np.sin(np.pi * T(.35) / .35), .02, .05), a + .75, -37, .1)
    for i, s in enumerate((0, .33, .84, 1.12, 1.55, 1.74)):
        if go + s < b - a - .1: near.put(key(), a + go + s, -25 + rng.uniform(-2, 1), -.15 + .07 * i)

    a, b = S["353"]; q = A["353"]; d = b - a; t = T(d); line = bp(nz(d), 320, 2900, 3) + .10 * hum(d, 120, .01, .01) / 2; low = lp(nz(d), 230)      # a line that is open, and nobody speaking on it. when he knows, there is more of it
    k = ease((t - q["knows"]) / 1.0); near.put(fade(line / line.std() * (.75 + .45 * k) + 1.6 * low / low.std() * k, .03, .10), a, -38)
    a, b = S["354"]; dry.put(fade(wide(b - a, lambda z: lp(nz(z), 170)), .08, .10), a, -35); near.put(lp(hum(b - a, 50, .1, .1), 180), a, -46); hall.put(lp(clunk(58, 1., .5), 900), a + .02, -29)
    a, b = S["355"]; near.put(lp(hum(b - a, 120, .02, .03), 700), a, -48); [near.put(lp(key(), 1500), a + A["355"]["dots"] + .105 * i, -29 + (i % 3), -.4 + .08 * i) for i in range(11)]
    a, b = S["356"]; near.put(lp(buzz(), 420), a + A["356"]["digits"], -25, .1)

    a, b = S["357"]; q = A["357"]                             # he says it, he stops, and it goes
    for i, s in enumerate(q["drop"]):
        x = add(sand(.62, 5200, 900) * np.minimum(1, T(.62) / .05), late(.45 * sand(.34, 1500, 600) * np.exp(-T(.34) / .10), .55)); near.put(fade(x, .01, .08), a + s, -13 + .5 * i, -.4 + .3 * i); near.put(lp(clunk(54 - 4 * i, 1., .05), 260), a + s + .54, -15 + i, -.4 + .3 * i)
    near.put(fade(bp(nz(.13), 500, 3200) * np.linspace(.2, 1, int(.13 * R)), .02, .005), a + q["stop"] - .04, -24, .2); raw(plate(), a + q["stop"] + .10, -10)
    a, b = S["358"]; m = A["358"]["map"]; o = a + m[1][0]     # a quiet dry morning, a bird or two; a latch; and a room with somebody in it, which is only a warmer quiet
    dry.put(fade(wide(b - a, lambda z: lp(nz(z), 700)), .05, .10), a, -45); [near.put(chirp(q), a + v, -35, p) for q, v, p in ((3100, .35, -.7), (3600, .82, -.6), (2700, 3.9, .7))]; near.put(add(tick(.6), late(clunk(135, .8, .6)[:int(.25 * R)], .05)), o, -21); near.put(fade(bp(nz(.7), 240, 900) * (rng.random(int(.7 * R)) < .25), .1, .2), o + .12, -34); z = b - o - .25; near.put(fade(wide(z, lambda y: lp(nz(y), 320)), .9, .10), o + .25, -35)
    a, b = S["359"]; q = A["359"]; near.put(fade(bp(nz(.75), 160, 1100) * np.sin(np.pi * T(.75) / .75) ** .5 + .3 * lp(hum(.75, 70, .05, .05), 300), .03, .05), a + q["open"], -32); near.put(add(tick(.5), .5 * clunk(150, .6, .5)[:int(.12 * R)]), a + q["open"] + .75, -28)
    near.put(fade(wide(b - a, lambda z: lp(nz(z), 200)), .1, .1), a, -46); g, e = q["pour"]; near.put(fade(sand(max(e + .35 - g - .12, .3), 4600, 3000, 1.4), .06, .25), a + g + .12, -26, .05)
    a, b = S["359b"]; q = A["359b"]; s0, s1 = q["scan"]       # plastic on glass; the light goes along under it; it parks
    near.put(fade(bp(nz(.45), 1300, 6000) * np.exp(-T(.45) / .20), .01, .05), a + q["slide"], -30, .4); near.put(tick(.6), a + q["slide"] + .50, -26, .1); d = s1 - s0; t = T(d)
    near.put(fade(lp(sum(np.sin(2 * np.pi * f * t + f) / j for j, f in enumerate((148, 296, 444, 1184), 1)) * (.8 + .2 * np.sin(2 * np.pi * 37 * t)), 1500) + .10 * bp(nz(d), 500, 2500), .06, .06), a + s0, -33); near.put(add(tick(.5), .8 * clunk(112, .7, .3)[:int(.15 * R)]), a + s1 + .06, -28, .3)

    a, b = S["359c"]; o = a + A["359c"]["other"]             # a lamp is swung round on its stand, from one man to the other
    near.put(fade(wide(b - a - .1, lambda z: lp(nz(z), 180)), .2, .4), a, -50); near.put(fade(bp(nz(.42), 300, 1500) * np.sin(np.pi * T(.42) / .42), .05, .08), o, -36, .1); near.put(add(tick(.5), late(.6 * clunk(150, .6, .3)[:int(.1 * R)], .02)), o + .40, -26, .3)
    a, w = S["360"][0], A["360"]; near.put(fade(wide(S["360"][1] - a - 1., lambda z: lp(nz(z), 180)), .5, .8), a, -48)      # forty-seven, under the words and never over them; and then nearly four more
    u = np.linspace(0, 1, 4000)
    for i in range(47): near.put(fade(bp(nz(.11), 800, 4200), .01, .05), a + w["from"] + (w["to"] - w["from"]) * float(np.interp(i, marks(u), u)), (-29 if i < 5 else -36) + rng.uniform(-2, 1), -.4 + .8 * (i % 25) / 25)
    for i, d in enumerate((.28, .28, .28, .25)): near.put(fade(bp(nz(d), 600, 3600) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 9 * T(d)))), .02, .02), a + w["more"] + .36 * i + .02, -27, .4)

    a, b = S["330"][0], S["334"][1]; d = b - a; y = claps(d, 130); t = np.arange(len(y)) / R; q = S["334"][0] - a; e = np.interp(t, [0, .5, S["332"][0] - a - .01, S["332"][0] - a, S["332"][1] - a, S["332"][1] - a + .01, q, q + 3.6, d - .6, d], [0, 1, 1, .42, .42, 1, 1, .75, .62, 0]); hall.put(y * e[:, None], a, -15)
    near.put(buzz(), S["331"][0] + .15, -21); f = A["332"]["falls"]; [near.put(tick(.8), S["332"][0] + k[0] + .02 * j, -27) for k in f[1:] for j in range(7)]; near.put(clunk(58, 1., .3), S["332"][0] + f[-1][0] + .22, -19)
    g = S["334"][0]; near.put(buzz(), g + .1, -26, -.4); near.put(buzz(), g + .7, -26, .5)
    for q, p in zip(np.sort(rng.uniform(1.0, 3.6, 16)), rng.uniform(-.9, .9, 16)): near.put(buzz(), g + q, -31, p)
    a = S["334"][0]; near.put(tick(.45), a + (5.05 - A["334"]["in"]) / A["334"]["speed"], -17); near.put(lp(clunk(64, 1., .2), 700), a + (5.05 - A["334"]["in"]) / A["334"]["speed"], -20)
    return stage(cut, n, 0, dry=dry, near=near, hall=hall)
