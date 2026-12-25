"""The building the three shots share: a pin-tumbler lock, its key, and a corridor of doors. Units are centimetres."""
from ss3d import *

# ---- the lock. Its axis runs along +y, its face is at y = 0, and the plug's centre is PLUG_Z.
PLUG_Z, PLUG_R = -0.45, 0.65
GAP = PLUG_Z + PLUG_R                      # where the plug ends and the shell begins: the line every cut must meet
PINS = [0.75 + 0.52 * i for i in range(5)]
CUTS = [-0.20, -0.44, -0.10, -0.36, -0.26]   # how high the key holds each pin
REST, CREST, TIP = -0.60, -0.02, 3.35
TOP_PIN, WELL_TOP = 0.36, 1.27


def key_edge(y):
    """The height of the key's edge, y from its shoulder. The pins ride on exactly this line."""
    if y > TIP:
        return -9
    z = CREST
    for p, c in zip(PINS, CUTS):
        z = min(z, c + max(0, abs(y - p) - 0.10) * 1.7)
    return min(z, -0.85 + (TIP - y) * 1.6)


def make_key():
    m = metal("steel", 0.28, brushed="y", grain=5)
    n = 200
    top = [(TIP * i / n, max(key_edge(TIP * i / n), -0.84)) for i in range(n + 1)] + [(TIP, -0.86), (0, -0.86)]
    k = len(top)
    blade = mesh("blade", [(-0.1, y, z) for y, z in top] + [(0.1, y, z) for y, z in top],
                 [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)
    cut(soften(blade, 0.02, 2), box((0.12, 4, 0.09), (-0.115, 1.7, -0.62), bevel=0))
    bow = cut(soften(cylinder(1.15, 0.26, (0, -1.6, -0.45), m, "x", 0), 0.05), cylinder(0.32, 1, (0, -2.25, -0.45), axis="x", bevel=0))
    neck = box((0.26, 0.9, 1.0), (0, -0.44, -0.42), m, 0.04)
    return [blade, bow, neck]


def make_pins():
    low, high, coil = metal("copper", 0.24), metal((0.50, 0.56, 0.64), 0.2), metal("steel", 0.3)
    out = []
    for y, c in zip(PINS, CUTS):
        n = GAP - c
        a = lathe([(0.03, 0), (0.155, 0.1), (0.155, n - 0.02), (0.14, n)], (0, y, REST), low, sides=48, bevel=0.01)
        b = lathe([(0.13, 0), (0.155, 0.03), (0.155, TOP_PIN - 0.03), (0.13, TOP_PIN)], (0, y, REST + n), high, sides=48, bevel=0.01)
        turns = 7
        s = tube([(0.115 * math.cos(math.tau * turns * j / 180), 0.115 * math.sin(math.tau * turns * j / 180), j / 180) for j in range(181)], 0.018, coil)
        out.append((a, b, s, y, n))
    return out


def set_pins(pins, out_by):
    """Rest the pins on the key when it is `out_by` short of home."""
    for a, b, s, y, n in pins:
        z = max(REST, key_edge(y + out_by))
        a.location.z, b.location.z = z, z + n
        s.location = (0, y, z + n + TOP_PIN)
        s.scale.z = WELL_TOP - (z + n + TOP_PIN)


def make_lock(half=None):
    """(shell, plug). half: -1 the side facing the viewer, 1 the far side, None both."""
    brass = metal("brass", 0.3, brushed="y" if half else None, grain=6)
    shell = lathe([(1.45, 0), (1.55, 0.1), (1.55, 3.5), (1.5, 3.55)], (0, 0, 0), brass, "y")
    plug = lathe([(PLUG_R - 0.03, -0.06), (PLUG_R, -0.02), (PLUG_R, 3.6), (PLUG_R - 0.04, 3.65)], (0, 0, PLUG_Z),
                 metal("brass", 0.34, brushed="y") if half else metal("steel", 0.3), "y")
    bore = cylinder(PLUG_R + 0.012, 6, (0, 2, PLUG_Z), axis="y", bevel=0)
    wells = [cylinder(0.172, 1.9, (0, y, 0.33), bevel=0, sides=48) for y in PINS]
    cut(shell, bore, *wells)
    cut(plug, *wells, box((0.25, 4.45, 0.92), (0, 1.225, -0.44), bevel=0))
    if half:
        side = box((4, 12, 8), (2 * half, 2, 0), bevel=0)
        keep(shell, side)
        keep(plug, side)
    return bake(soften(shell, 0.018, 2)), bake(soften(plug, 0.018, 2))


# ---- the corridor. It runs along y towards the end door at y = 0, floor at z = 0.
WIDE, HIGH, LONG = 120, 270, 1500
DOOR_W, DOOR_H, LOCK_Z = 92, 208, 104
SIDE_DOORS = [(-150 - 215 * i, s) for i in range(4) for s in (-1, 1)]


class Finish:
    def __init__(self, shot):
        self.wall = plaster((0.20, 0.23, 0.25), 0.25)
        self.panel = paint((0.050, 0.075, 0.085), 0.42, 0.3)
        self.floor = wood((0.13, 0.062, 0.03), "y", 0.35)
        self.door = wood((0.085, 0.026, 0.014), "z", 0.5)
        self.brass = metal("brass", 0.26, grain=1.5)
        self.shade = glow((1, 0.56, 0.24), 7)
        self.warm = (1, 0.60, 0.30)


def door_leaf(fin, lock=False):
    """A door in its own space: hinge on the z axis, the leaf along +x, its face towards -y. Returns the pivot. Scaling the
    pivot by -1 along x hangs it on the other side."""
    w, h = DOOR_W, DOOR_H
    parts = [box((w - 1, 4, h - 1.5), (w / 2, 2, h / 2), fin.door, 0.4)]
    for z, tall in ((52, 72), (156, 78)):
        parts += [box((w - 26, 1.6, tall), (w / 2, -0.2, z), fin.door, 0.7), box((w - 40, 2.4, tall - 14), (w / 2, -0.6, z), fin.door, 1.0)]
    x = w - 8
    rose = lathe([(1.56, -0.35), (2.1, -0.6), (2.6, -0.45), (2.8, 0)], (x, 0, LOCK_Z), fin.brass, "y", bevel=0.05)
    knob = lathe([(3.2, 0), (3.2, -0.5), (2.2, -0.9), (1.1, -1.3), (0.95, -3), (1.5, -3.6), (2.7, -4.4), (3.1, -5.6), (2.8, -6.8), (1.7, -7.5), (0, -7.7)],
                 (x, 0, LOCK_Z - 11), fin.brass, "y", round_=True)
    parts += [rose, knob]
    if lock:
        for o in make_lock():
            o.location = (x, o.location.y - 0.9, LOCK_Z + o.location.z)
            parts.append(o)
    else:
        parts.append(cylinder(1.5, 0.8, (x, -0.2, LOCK_Z), fin.brass, "y"))
    return group(*parts)


def corridor(shot, side_doors=False):
    """Walls, floor, lamps and doors. Returns (the end door's pivot, [(pivot, y, side), ...])."""
    fin = Finish(shot)
    box((2 * WIDE + 700, LONG + 200, 6), (0, -LONG / 2, -3), fin.floor, 0)
    seam = paint((0.02, 0.012, 0.008), 0.7)
    for i in range(-11, 12):
        box((0.5, LONG, 0.1), (i * 11, -LONG / 2, 0.02), seam, 0)
    box((2 * WIDE, LONG, 6), (0, -LONG / 2, HIGH + 3), fin.wall, 0)
    fw = DOOR_W / 2 + 1

    def frame(turn, at):
        parts = [box((8, 15, DOOR_H + 8), (s * (fw + 4), 5, DOOR_H / 2 + 4), fin.panel, 0.8) for s in (-1, 1)]
        parts.append(box((2 * fw + 18, 16, 9), (0, 5, DOOR_H + 4.5), fin.panel, 0.8))
        g = group(*parts)
        g.location, g.rotation_euler.z = at, turn

    # the end wall
    for s in (-1, 1):
        box((WIDE - fw, 12, HIGH), (s * (WIDE + fw) / 2, 6, HIGH / 2), fin.wall, 0)
    box((2 * fw, 12, HIGH - DOOR_H), (0, 6, (HIGH + DOOR_H) / 2), fin.wall, 0)
    frame(0, (0, 0, 0))
    end = door_leaf(fin, lock=not side_doors)
    end.location = (-DOOR_W / 2, 1, 0)
    # the side walls, with gaps where doors stand
    side = []
    for s in (-1, 1):
        at = sorted(y for y, k in SIDE_DOORS if k == s) if side_doors else []
        edges = [-LONG] + [e for y in at for e in (y - fw, y + fw)] + [0]
        for a, b in zip(edges[::2], edges[1::2]):
            n, m = b - a, (a + b) / 2
            box((12, n, HIGH), (s * (WIDE + 6), m, HIGH / 2), fin.wall, 0)
            box((2.5, n, 92), (s * (WIDE - 1), m, 46), fin.panel, 0.3)
            box((5, n, 5), (s * (WIDE - 2), m, 94), fin.panel, 0.8)
            box((4, n, 15), (s * (WIDE - 2), m, 7.5), fin.panel, 0.8)
            k = max(1, round(n / 62))
            for i in range(k):
                box((1.6, n / k - 14, 56), (s * (WIDE - 2.6), a + (i + 0.5) * n / k, 52), fin.panel, 0.7)
        for y in at:
            box((12, 2 * fw, HIGH - DOOR_H), (s * (WIDE + 6), y, (HIGH + DOOR_H) / 2), fin.wall, 0)
            frame(-s * math.pi / 2, (s * WIDE, y, 0))
            d = door_leaf(fin)
            # hinged on the side nearer to us, so an open door shows its room, not its back
            d.location, d.rotation_euler.z, d.scale.x = (s * (WIDE + 1), y - DOOR_W / 2, 0), -s * math.pi / 2, -s
            side.append((d, y, s))
    # lamps between the doors
    for y in ([-258, -473, -688, -903] if side_doors else [-110, -420]):
        for s in ((-1, 1) if side_doors else (-1,)):
            lathe([(6.5, -8), (9.5, 8)], (s * (WIDE - 15), y, 176), fin.shade, sides=40, round_=True)
            box((16, 2, 2), (s * (WIDE - 8), y, 162), fin.brass, 0.3)
            lamp((s * (WIDE - 28), y, 182), 90, 0.35 if side_doors else 0.75, fin.warm, 7)
    return end, side
