"""Sections 4 and 5 by ear. December has a sound for each room. After the filing there is almost nothing, and then a message goes."""
import numpy as np
from sound import R, T, Bus, add, bp, clunk, fade, hp, late, lp, modes, nz, rng, stage
from sounds.suppose import door, hum, ring, tick


def effects(cut, n):
    S = {s["id"].split("-")[0]: (s["f0"] / 30, s["f1"] / 30) for s in cut.shots}; A = {s["id"].split("-")[0]: s.get("args", {}) for s in cut.shots}; dry, near, hall = Bus(n), Bus(n), Bus(n)
    def air(k, g, f=500, a=.3, b=.15): p, q = S[k]; dry.put(fade(np.stack([lp(nz(q - p), f) for _ in range(2)], 1), a, b), p, g)
    a, b = S["401"]; t = T(b - a); dry.put(fade(np.stack([bp(nz(b - a), 250, 900) * (.55 + .45 * np.sin(.8 * t + p)) for p in (0, 1.2)], 1), 1.0, .2), a, -33)      # wind
    q = a + A["401"]["crack"]; near.put(add(bp(nz(.5), 700, 6000) * np.exp(-T(.5) / .05), .8 * clunk(48, 1., .5)), q, -15); [near.put(tick(rng.uniform(.5, .9)), q + .03 + r, -26) for r in rng.uniform(0, .7, 14)]; near.put(fade(lp(nz(1.8), 300), .1, 1.2), q + .2, -27)
    air("402", -40, 260); hall.put(ring(196, .6), S["402"][0] + .1, -36)
    air("403", -42, 900); near.put(hum(S["403"][1] - S["403"][0], 100, .1, .05), S["403"][0], -45); hall.put(add(clunk(150, .4, .9), .4 * ring(1500, .05)), S["403"][0] + .12, -29)
    air("404", -43, 700); a = S["404"][0]; q = a + A["404"]["crack"]
    for r in np.linspace(0, .5, 9): near.put(add(ring(rng.uniform(2200, 3900), .012), tick(1.1)), q + r + rng.uniform(0, .03), -25, .2)
    q = a + A["404"]["fall"]
    for i in range(4):                                         # four tiles, and the floor a long way down
        near.put(tick(.8), q + .13 * i, -27, .3)
        for _ in range(7): hall.put(add(ring(rng.uniform(1500, 3600), .035), .5 * tick(.7)), q + .13 * i + .82 + rng.uniform(0, .13), -25, rng.uniform(-.1, .6))
    air("405", -44, 400); hall.put(ring(3100, .05), S["405"][0] + .9, -31)
    a = S["406"][0]; u = a + A["406"]["touch"]; near.put(fade(lp(nz(.5), 500) * (.6 + .4 * np.sin(2 * np.pi * 14 * T(.5))), .1, .02), u - .92, -34, -.1)
    for d, g in ((0, -14), (.36, -20), (.60, -25), (.76, -30)): near.put(add(clunk(210, .8, .7), .5 * ring(1240, .16)), u + d, g, .1)
    near.put(fade(lp(nz(1.4), 420), .05, .7), u + .8, -38, .1)
    for d, g in ((0, -25), (.36, -31), (.60, -36)): near.put(add(clunk(230, .8, .6), .4 * ring(1320, .14)), a + A["406"]["first"] + d, g, -.1)      # the step before, quieter: he is speaking
    a, b = S["407"]; dry.put(fade(lp(nz(b - a), 300), .2, .2), a, -42)
    for i, g in enumerate(A["407"]["go"]): d = min(2.6, b - a - g); near.put(fade(add(bp(nz(d), 1200, 4200), .30 * np.sin(2 * np.pi * 2960 * T(d)) * (rng.random(int(d * R)) < .3)), .15, .6), a + g, -31 - i, (-.1, .7, -.6, .5, -.4)[i]); near.put(ring(3150 + 140 * i, .10), a + g + min(d, 1.7), -30, (.3, .6, -.7, .6, -.5)[i])
    a, b = S["408"]; hall.put(hum(b - S["407b"][0], 100, .2, .05), S["407b"][0], -39); w = A["408"]["play"]; k = max(range(len(w)), key=lambda i: (w[i][1] if i < len(w) - 2 else 0, i)); m = next(i for i in range(k, len(w)) if w[i][1] < 1)      # doors: opened as far as k, shut again by m, then all of them
    leg = lambda q: lambda c: a + float(np.interp(c, [p[1] for p in q], [p[0] for p in q])); at, back, all_ = leg(w[:k]), leg(w[k:m + 1][::-1]), leg(w[m + 1:])
    near.put(tick(.5), at(1.) - .05, -22, .4); hall.put(door(1.6), at(1.05), -27, .4)
    for i, c in enumerate(np.linspace(2.5, 4.4, 9)): hall.put(add(clunk(80 + 5 * i, .8, .7)), at(c), -20 - i * .6, (-1) ** i * .5)
    for i, c in enumerate(np.linspace(4.2, 1.0, 8)): hall.put(add(clunk(110 + 6 * i, .6, .8), late(.5 * ring(1500, .04), .05)), back(c), -25, (-1) ** i * .5)      # and locked
    for i, c in enumerate(np.linspace(1.2, 6.2, 20)): hall.put(clunk(70 + 3 * i, .9, .6), all_(c), -21 - i * .4, (-1) ** i * .4)
    hall.put(clunk(44, 1.3, .3), all_(6.2) + .1, -17)
    a, b = S["409"]; d = b - a; t = T(d); near.put(fade(hum(d, 100, .4, .05) * (.4 + .6 * t / d) + .25 * lp(nz(d), 1800), .4, .04), a, -23)
    for i, q in enumerate(np.arange(.35, d - .2, .22)): hall.put(clunk(62 + i, 1., .6), a + q, -24, (-1) ** i * .6)
    # ---- custody
    a, b = S["501"]; air("501", -41, 1500, .3, .3); [near.put(ring(q, .22), a + r, -30, .05) for q, r in ((2350, .12), (2620, .30), (2350, 1.65))]
    for q in (.9, 1.15, 3.1): hall.put(bp(late(np.sin(2 * np.pi * (3300 + 900 * np.sin(2 * np.pi * 9 * T(.13))) * T(.13)) * np.sin(np.pi * T(.13) / .13), .0), 2000, 6000), a + q, -42, -.7)                                                        # a bird, outside
    air("502", -42, 1500); near.put(bp(nz(.35), 1200, 6500) * np.sin(np.pi * T(.35) / .35), S["502"][0], -33)
    air("503", -44, 500); near.put(fade(bp(nz(A["503"]["fit"]), 900, 3800), .2, .1), S["503"][0], -38); near.put(clunk(120, .5, .8), S["503"][0] + A["503"]["fit"], -23)
    air("504", -39, 340); hall.put(add(clunk(58, .8, .7), .6 * ring(740, .5)), S["504"][0] + .05, -24)
    air("505", -45, 1500, .3, 1.5); air("505d", -39, 340)
    a, b = S["506"]; off = A["506"]["off"]; t = T(b - a); step = np.interp(t, sum([[q, q + .08] for q in off], []), sum([[1 - i / 6, 1 - (i + 1) / 6] for i in range(6)], [])); dry.put(fade(np.stack([lp(nz(b - a), 900) + .5 * hum(b - a, 120, .1, .1) for _ in range(2)], 1) * step[:, None] ** 1.3, .15, .3), a, -30)
    for i, q in enumerate(off): hall.put(add(clunk(52 + 3 * i, 1.1, .7), .3 * ring(900, .12)), a + q, -22, (-1) ** i * .3)
    air("507", -46, 260); air("508", -36, 420, 1.5, .4)
    a = S["509"][0]; g = a + A["509"]["go"]; air("509", -46, 300); t = T(.30); near.put(fade(np.sin(2 * np.pi * np.cumsum(520 + 900 * (t / .30) ** 2) / R) + .25 * bp(nz(.30), 1500, 6000), .03, .14), g, -21, .1); near.put(ring(1568, .10), g + .78, -30, .1)
    a = S["510"][0]; near.put(tick(.5), a + (5.35 - 3.6) / .9, -25, -.4); dry.put(np.stack([lp(nz(S["511"][1] - a), 240) for _ in range(2)], 1), a, -43)                    # the room, and nothing else
    near.put(clunk(90, .5, .6), S["511"][0] + A["511"]["on"], -25, .15); near.put(tick(.45), S["604"][0] + A["604"]["out"], -26)
    return stage(cut, n, 0, dry=dry, near=near, hall=hall)
