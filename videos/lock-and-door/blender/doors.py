"""04-doors. One key, and every door along the corridor opens: the size of the hole is the length of the corridor."""
from ss3d import *
from place import DOOR_H, DOOR_W, WIDE, corridor


def build(shot):
    _, side = corridor(shot, side_doors=True)
    world((0.10, 0.16, 0.26), 0.06)
    softbox((0, -1150, 240), (0, -300, 60), 120, 0.16, (0.55, 0.70, 1), seen=0)
    order = sorted(side, key=lambda d: (d[1], d[2]))         # the nearest to us first
    warm = mix(shot.color("accent-3"), (1, 0.42, 0.14), 0.5)      # the theme's gold, warmed: on blue paint gold alone turns green
    rooms, walls = [], plaster((0.55, 0.50, 0.42), 0.25)
    for i, (pivot, y, s) in enumerate(order):
        light = glow(warm, 0)
        box((2, 205, 300), (s * (WIDE + 230), y, 130), light, 0)
        box((226, 205, 4), (s * (WIDE + 125), y, 262), walls, 0)
        for e in (-1, 1):
            box((226, 4, 270), (s * (WIDE + 125), y + e * 104, 130), walls, 0)
        beam = softbox((s * (WIDE + 150), y, 175), (s * 30, y, 10), 80, 1.5, warm, tall=150, seen=0)
        rooms.append((pivot, s, light, beam, beam.data.energy, pivot.rotation_euler.z))
        shot.pin(f"door{i + 1}", (s * (WIDE - 6), y, DOOR_H + 14))
    haze((2 * WIDE - 6, 1180, 262), (0, -620, 134), 0.00025)
    cam = camera(24)
    first, last = shot.beat("turn"), shot.length - 1.6
    gap = min(0.42, (last - first) / len(rooms))

    def frame(t):
        for i, (pivot, s, light, beam, watts, shut) in enumerate(rooms):
            k = ease((t - first - i * gap) / 1.3)
            pivot.rotation_euler.z = shut + s * math.radians(-80) * k
            light.level, beam.data.energy = 3.2 * k, watts * k
        a = ease(t / shot.length)
        look(cam, (0, lerp(-1130, -985, a), lerp(150, 142, a)), (0, -200, 112))

    shot.animate(frame)
