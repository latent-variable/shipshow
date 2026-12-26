"""python3 flash.py cut.toml film.mp4    flashing, measured in the finished picture (WCAG 2.3.1: never more than three in any second).
A flash is a pair of opposite changes in relative luminance of a tenth or more, the darker side under .8. Every hard cut can count as half of one.
It counts when, over all, a quarter of any window a third of the frame wide and high goes the same way within three frames, so letters or
lamps that only travel past do not count, and a tube that strikes, static, or a run of hard cuts does. More than 3 = over the limit.
light = relative luminance, as the standard has it. picture = the same on the picture's own scale, which is stricter in the dark.
red = saturated red. small = the same over 4 % of a window: moving lettering trips it too, so those are looked at by eye."""
import subprocess
import sys
import numpy as np
from kit.cut import Cut

W, H, FPS = 96, 54, 30


def turns(Y):
    """For every place, the frames at which the light has gone up (1) or down (-1) by a tenth since its last turn."""
    lo, hi, way, out = Y[0].copy(), Y[0].copy(), np.zeros(Y[0].shape, "i1"), np.zeros(Y.shape, "i1")
    for i, y in enumerate(Y):
        lo, hi = np.minimum(lo, y), np.maximum(hi, y)
        up, dn = (way != 1) & (y - lo >= .1) & (lo < .8), (way != -1) & (hi - y >= .1) & (y < .8)
        out[i] = up.astype("i1") - dn; way = np.where(up, 1, np.where(dn, -1, way)); lo = np.where(up | (way == -1), y, lo); hi = np.where(dn | (way == 1), y, hi)
    return out


def together(q):
    """How much of each window (a third by a third) turned the same way at once, up less down: in one frame, or over three that agree."""
    s = np.pad(q.astype("f4").cumsum(1).cumsum(2), ((0, 0), (1, 0), (1, 0))); h, w = H // 3, W // 3
    g = ((s[:, h:, w:] - s[:, :-h, w:] - s[:, h:, :-w] + s[:, :-h, :-w]) / (h * w))[:, ::3, ::5]; a, b = np.roll(g, 1, 0), np.roll(g, 2, 0)
    agree = ((g >= -.03) & (a >= -.03) & (b >= -.03)) | ((g <= .03) & (a <= .03) & (b <= .03)); return np.where(agree, g + a + b, g)


def count(q, need=.25):
    """Flashes (pairs of turns) inside each second, for every window."""
    g = together(q); U, D = g >= need, g <= -need; way = np.zeros(U.shape[1:], "i1"); E = np.zeros(U.shape, "i4")
    for i in range(len(U)): e = np.where(U[i] & (way != 1), 1, np.where(D[i] & (way != -1), -1, 0)); E[i] = e != 0; way = np.where(e != 0, e, way)
    t = np.cumsum(np.concatenate([np.zeros((1, *E.shape[1:]), "i4"), E]), 0); n = len(E); return [((t[min(n, i + FPS)] - t[i]) / 2).max() for i in range(n)]


if __name__ == "__main__":
    c = Cut(sys.argv[1]); p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "3", "-i", sys.argv[2], "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE).stdout
    v = np.frombuffer(p, "u1").reshape(-1, H, W, 3) / 255.; x = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); k = [.2126, .7152, .0722]
    red = np.where(v[..., 0] >= .8 * np.maximum(v.sum(-1), .15), np.clip(x[..., 0] - x[..., 1] - x[..., 2], 0, 1) * 1.6, 0.)       # saturated red, a sixteenth is a turn
    kinds = dict(light=count(turns(x @ k)), picture=count(turns(v @ k)), red=count(turns(red)), small=count(turns(v @ k), .04)); top = {}
    for name, r in kinds.items():
        for i, z in enumerate(r):
            s = next((s["id"] for s in c.shots if s["f0"] <= i < s["f1"]), "end")
            if z >= 2 and z > top.get((name, s), (0,))[0]: top[name, s] = (z, i / FPS)
    for (name, s), (z, at) in sorted(top.items(), key=lambda q: q[1][1]):
        if name != "small" or z > 3: print(f"{at:7.2f}s  {s:18s} {name:8s} {z:.1f} in a second" + ("" if z <= 3 else "   look at it" if name == "small" else "   OVER"))
    print("flash check:", ", ".join(f"{n} {max(r):.1f}" for n, r in kinds.items()))
