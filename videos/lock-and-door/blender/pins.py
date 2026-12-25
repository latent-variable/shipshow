"""02-pins. The lock comes apart and the key goes in. Five pins ride the key's own edge, each to its own height, and the
barrel turns: a mechanism with depth, which a flat drawing has to explain in words."""
from ss3d import *
from place import GAP, PINS, PLUG_Z, make_key, make_lock, make_pins, set_pins


def build(shot):
    near, far = make_lock(-1), make_lock(1)
    pins, key = make_pins(), make_key()
    box((300, 300, 1), (0, 0, -3.4), paint(shot.color("card"), 0.35, 0.4), 0)
    world(shot.color("line"), 1.6)
    softbox((-9, -7, 11), (0, 1.8, 0), 7, 1.7, (1, 0.90, 0.78))
    softbox((-11, 9, 3), (0, 1.8, 0), 2, 0.8, (0.6, 0.8, 1), tall=9)
    softbox((8, 5, 8), (0, 1.8, 0), 6, 1.2, (0.55, 0.75, 1))
    softbox((-14, 0, 0.5), (0, 1, -0.4), 8, 0.7, (1, 0.94, 0.86))      # square on, so the flat of the key and the cut face shine
    barrel = group(far[1], *key, *[p[0] for p in pins], at=(0, 0, PLUG_Z))
    lid = group(*near)
    seam = glow(shot.color("accent-3"), 0)
    line = box((0.012, 3.5, 0.035), (-0.012, 1.8, GAP), seam, 0)
    cam = camera(62, blur=0.12)
    opened, turned = shot.after("open", 1.5), shot.after("turn", 1.1)
    pushed, lit, lined = shot.after("key", 2.4, -0.3), shot.after("gap", 0.6), shot.after("line", 0.6)
    keys = [o for o in key]
    home = {o.name: o.location.copy() for o in keys}
    for i, y in enumerate(PINS):
        shot.pin(f"pin{i + 1}", (0, y, 1.6))
    shot.pin("gap", (0, 3.6, GAP))

    def frame(t):
        k = opened(t)
        lid.location, lid.rotation_euler = (-10 * k, -1.5 * k, 5.5 * k * k), (0, -1.2 * k, 0)
        for o in near:
            o.hide_render = k > 0.985
        away = 6.4 * (1 - pushed(t))
        for o in keys:
            o.location = home[o.name] + Vector((0, -away, 0))
            o.hide_render = pushed(t) <= 0
        set_pins(pins, away)
        barrel.rotation_euler.y = math.radians(42) * turned(t)
        seam.level = 5 * lit(t) * (1 - 0.65 * pushed(t)) + 8 * lined(t) * (1 - turned(t))
        line.hide_render = lit(t) <= 0
        a = ease(t / shot.length)
        look(cam, mix((-12.6, -7.9, 4.2), (-15.0, -1.0, 2.5), a), mix((0, 1.0, 0.1), (0, 0.55, 0.05), a), focus=(-0.1, 1.6, 0))

    shot.animate(frame)
