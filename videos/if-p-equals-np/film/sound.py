"""The mix. Voice on top, one level bed at a time, and effects made here from arithmetic: no recording, no library."""
import json
import os
import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

R = 48000
rng = np.random.default_rng(1943)
db = lambda x: 10 ** (x / 20)
T = lambda s: np.arange(int(round(s * R))) / R
nz = lambda s: rng.standard_normal(int(round(s * R)))


def bp(x, a, b, o=2):
    return sosfilt(butter(o, [a, b], "band", fs=R, output="sos"), x, axis=0)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=R, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=R, output="sos"), x, axis=0)


def modes(f, a, d, s):
    t = T(s)
    return sum(A * np.sin(2 * np.pi * F * t + rng.uniform(0, 6)) * np.exp(-t / D) for F, A, D in zip(f, a, d))


def add(*xs):
    y = np.zeros(max(map(len, xs)))
    for x in xs:
        y[:len(x)] += x
    return y


def late(x, s):
    return np.concatenate([np.zeros(int(s * R)), x])


def key(space=False):
    """A quiet laptop key: a plastic tick, a small board under it, and the key coming back up."""
    f = rng.uniform(.92, 1.08) * (.72 if space else 1)
    a = modes([1900 * f, 3250 * f, 5200 * f], [.6, .5, .3], [.006, .004, .003], .05)
    b = np.sin(2 * np.pi * 210 * f * T(.06)) * np.exp(-T(.06) / .012) * .9
    c = bp(nz(.03), 1500, 8000) * np.exp(-T(.03) / .0025) * .35
    return add(a, b, c, late(.28 * add(a, c), rng.uniform(.055, .085)))


def clunk(f=70, body=1., bright=1.):
    t = T(.7)
    x = np.sin(2 * np.pi * (f + 34 * np.exp(-t / .02)) * t) * np.exp(-t / .10) * body
    return add(x, .22 * modes([311, 487, 742, 1190, 1833], [1, .8, .6, .4, .25], [.22, .17, .12, .08, .05], .7) * bright, .5 * bp(nz(.05), 300, 3500) * np.exp(-T(.05) / .006))


def ratchet(at, T0, vol=1.):
    """at: times of the teeth. Soft ticks close together become the whirr by themselves."""
    y = np.zeros(int((T0 + .3) * R))
    for q in at:
        k = add(modes([2300 * rng.uniform(.96, 1.04), 3900, 1250], [.5, .3, .6], [.005, .004, .010], .04), .3 * bp(nz(.012), 1500, 7000) * np.exp(-T(.012) / .002))
        i = int(q * R)
        if i + len(k) < len(y):
            y[i:i + len(k)] += k * rng.uniform(.6, 1)
    return y * vol


def room(x, size=.5, wet=.2, bright=4000, seed=3):
    r = np.random.default_rng(seed)
    n = int(size * 2.4 * R)
    t = np.arange(n) / R
    ir = r.standard_normal((n, 2)) * np.exp(-t / (size * .42))[:, None] * np.minimum(1, t / .004)[:, None]
    ir = hp(lp(ir, bright), 120)
    ir /= np.sqrt((ir ** 2).sum(0))
    N = len(x) + n
    m = 1 << int(np.ceil(np.log2(N)))
    w = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(x)]
    return x + wet * w


ROOMS = {                                                    # size, wet, how bright its walls are, where the source stops (Hz)
    "desk": (.38, .24, 3200, 5200), "void": (2.2, .60, 1700, 4200), "servers": (1.1, .50, 2300, 4600), "shop": (.62, .32, 2900, 5000),
    "archive": (.85, .42, 2500, 4600), "school": (.70, .36, 2700, 4800), "office": (.50, .28, 3000, 5000), "street": (1.5, .30, 1900, 4400),
    "cloth": (.30, .20, 2300, 4200), "vault": (1.3, .48, 2300, 4600), "press": (1.4, .46, 2100, 4400), "ballroom": (1.6, .50, 3000, 5200),
    "bedroom": (.40, .24, 2300, 4200), "desert": (1.8, .22, 1500, 4200), "gallery": (1.7, .48, 2600, 4800), "court": (1.2, .40, 2400, 4600)}
FAR = dict(dry=.45, near=1., hall=1.7)                       # how much of the room each bus hears


class Bus:
    """Effects are kept one by one until the end, so that each can be given the room of the shot it starts in (see stage)."""

    def __init__(self, n):
        self.x = np.zeros((n, 2)); self.put_ = []

    def put(self, y, at, gain, pan=0.):
        """gain is the peak, in dBFS."""
        y = np.asarray(y, float)
        y = y / (np.abs(y).max() + 1e-9) * db(gain)
        if y.ndim == 1:
            a = (pan + 1) * np.pi / 4
            y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.2
        i = int(round(at * R))
        if i < 0:
            y, i = y[-i:], 0
        self.put_.append((i, y[:max(0, len(self.x) - i)]))


def carry(y, lead, tail):
    """A bed that is heard before its picture and after it: borrowed from its own middle, so the pitch and the grain are the same."""
    x, L, Z = int(.3 * R), int(lead * R), int(tail * R)
    if L and len(y) > 2 * x + L:
        p = fade(y[x:x + L + x], lead * .9, .3); y = np.concatenate([p[:L], y]); y[L:L + x] += p[L:]
    if Z and len(y) > 2 * x + Z + L:
        p = fade(y[-x - Z - x:-x], .3, tail * .9); m = len(y); y = np.concatenate([y, p[x:]]); y[m - x:m] += p[:x]
    return y


def stage(cut, n, gain=2.5, **bus):
    """The rooms. In the cut list: room = "archive" holds from that shot until another is named; lead / tail = seconds its bed runs over the cuts."""
    out, now, spans = np.zeros((n, 2)), "desk", []
    for s in cut.shots:
        now = s.get("room", now); spans.append((s["f0"] * R // 30, s["f1"] * R // 30, now, s.get("lead", 0), s.get("tail", 0)))
    byroom = {}
    for k, b in bus.items():
        out += b.x
        for i, y in b.put_:
            j = max(0, sum(i + R // 20 >= a for a, *_ in spans) - 1); a, z, r, lead, tail = spans[j]
            if len(y) > 1.2 * R and (lead or tail):
                head, foot = lead * (abs(i - a) < R // 8), tail * (abs(i + len(y) - z) < R // 8)
                m = len(y); y = carry(y, head, foot); i -= int(head * R) if head and len(y) > m else 0
                if i < 0: y, i = y[-i:], 0
            if len(y): byroom.setdefault((j, r, k), []).append((i, y))
    for (j, r, k), es in byroom.items():
        size, wet, bright, top = ROOMS[r]; a = min(i for i, _ in es); z = max(i + len(y) for i, y in es); x = np.zeros((z - a + int(size * 2.4 * R), 2))
        for i, y in es: x[i - a:i - a + len(y)] += y
        if k != "dry": x = lp(x, top)                         # nothing is an inch from the ear
        x = room(x, size, min(.9, wet * FAR[k]), bright, 8 + j % 7); m = min(len(x), n - a); out[a:a + m] += x[:m]
    return out * db(gain)


def fade(y, a, b):
    n, m = int(a * R), int(b * R)
    y = np.array(y, float)
    e = np.ones(len(y))
    if n:
        e[:n] = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    if m:
        e[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return y * (e if y.ndim == 1 else e[:, None])


def level(x, target):
    return x * db(target - pyloudnorm.Meter(R).integrated_loudness(x))


def load(p):
    x, r = sf.read(p, always_2d=True)
    if r != R:
        x = resample_poly(x, R // np.gcd(R, r), r // np.gcd(R, r), axis=0)
    return np.repeat(x, 2, 1) if x.shape[1] == 1 else x


def voice(cut, n):
    from mix2 import dark                                    # the whole chain on his voice, one function: change it there
    out = np.zeros((n, 2))
    for v in cut.voice.values():
        x = dark(np.concatenate([load(v["file"]), np.zeros((R // 2, 2))])) * db(v["gain"])
        for q, r in reversed(v.get("slips", [])):               # his rests, cut in the middle of the breath
            k, m = int(q * R), int(.02 * R)
            e = np.linspace(1, 0, m)[:, None]
            if r < 0: c = int(-r * R / 2); x = np.concatenate([x[:k - c - m], x[k - c - m:k - c] * e, x[k + c:k + c + m] * e[::-1], x[k + c + m:]]); continue          # or less rest than he took
            x = np.concatenate([x[:k - m], x[k - m:k] * e, np.zeros((int(r * R), 2)), x[k:k + m] * e[::-1], x[k + m:]])
        i = int(v["at"] * R)
        out[i:i + len(x)] += x[:n - i]
    return out


def ride(x, target=-20., much=.6):
    """A cue that was made with loud and quiet minutes, evened by a slow hand: 'much' of the way, never more than 10 dB."""
    k = R // 10; e = np.sqrt(np.add.reduceat((x ** 2).mean(1), np.arange(0, len(x), k)) / k).clip(db(-60)); q = np.pad(20 * np.log10(e), 30, "edge")
    w = np.hanning(41); q = np.convolve(q, w / w.sum(), "same")[30:-30]; g = np.clip((target - 3 - q) * much, -10, 10)
    return x * db(np.interp(np.arange(len(x)), np.arange(len(g)) * k + k / 2, g))[:, None]


def music(cut, n):
    """[[music]] file, at, until, in, up, down, gain (dB against the other cues). blend() decides how loud it is from second to second."""
    out = np.zeros((n, 2))
    for m in cut.d.get("music", []):
        a, b = cut.t(m["at"]), cut.t(m["until"]); i0 = int(m.get("in", 0) * R)
        if not os.path.exists(cut.path(m["file"])): print("NO CUE YET:", m["file"]); continue
        x = load(cut.path(m["file"]))[i0:i0 + int((b - a) * R)]
        x = level(ride(x), -20. + m.get("gain", 0))
        i = int(a * R); x = fade(x, m.get("up", 2.), m.get("down", 1.))[:n - i]
        out[i:i + len(x)] += x
    return out


def talk(v):
    """0 where he rests, 1 where he speaks: down in a third of a second, back up slowly."""
    e = np.sqrt(sosfiltfilt(butter(1, 3, "low", fs=R, output="sos"), (v ** 2).mean(1)).clip(1e-10)); t = np.clip((20 * np.log10(e) + 46) / 14, 0, 1)
    k = R // 100; q = t[::k].copy(); a, b, y = np.exp(-1 / 30.), np.exp(-1 / 110.), q[0]
    for i, z in enumerate(q): y = z + (y - z) * (a if z > y else b); q[i] = y
    return np.interp(np.arange(len(t)), np.arange(len(q)) * k, q)[:, None]


HIS = (250, 3800)                                            # the band his words live in
band = lambda x: sosfiltfilt(butter(2, HIS, "band", fs=R, output="sos"), x, axis=0)
slow = lambda x, f: sosfiltfilt(butter(1, f, "low", fs=R, output="sos"), x)


def blend(v, m, e, rest=-20., under=-30., fx_under=-9.):
    """One thing at a time. The score gives way to a loud effect; both give way to him, most of all in his own band."""
    t = talk(v); p = lambda x, f: np.sqrt(slow((x ** 2).mean(1), f).clip(1e-10)); m = m * db(rest + 20.)
    busy = slow(np.clip((20 * np.log10(p(e, 1.5) / p(m, 1.5)) + 9) / 12, 0, 1), .8).clip(0, 1)[:, None]
    m = m * db(-11 * busy) * db((under - rest) * t); m = m - .6 * t * band(m)
    e = e * db(fx_under * t); return m, e - .6 * t * band(e)


def words(cut):
    return [(v["at"] + w["at"], max(v["at"] + w["end"] + w.get("ring", 0), v["at"] + w["at"] + .14), w["w"], k) for k, v in cut.voice.items() for w in v["words"]]


def clearance(cut, v, bed):
    """For every word: how many dB he stands above everything else, in his own band."""
    q, b = band(v), band(bed); f = lambda x, a, z: 20 * np.log10(np.sqrt((x[int(a * R):int(z * R)] ** 2).mean()) + 1e-7)
    return [(round(f(q, a, z) - f(b, a, z), 1), w, k, round(a, 2)) for a, z, w, k in words(cut)]


def clear(cut, v, parts, want=14.):
    """Whatever is still too near a word is taken down, in his band only, for as long as the word lasts."""
    n = len(v); need = np.zeros(n)
    for d, w, k, a in clearance(cut, v, sum(parts)):
        z = next(z for a_, z, *_ in words(cut) if round(a_, 2) == a); i, j = int((a - .05) * R), int((z + .05) * R); i = max(0, i); need[i:j] = np.maximum(need[i:j], max(0, want - d) * 1.3)
    from scipy.ndimage import maximum_filter1d
    g = np.convolve(np.pad(maximum_filter1d(need[::48], 180), 60, "edge"), np.hanning(121) / 60, "same")[60:-60]
    g = 1 - db(-np.interp(np.arange(n), np.arange(len(g)) * 48, g))[:, None]
    return [p - g * band(p) for p in parts]


def effects(cut, n):
    import importlib
    return importlib.import_module("sounds." + cut.d["film"].get("sounds", "opening")).effects(cut, n)


def limit(x, ceil=-2.):
    """Look-ahead limiter, 4x oversampled peaks."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    p = p[:len(p) // 4 * 4].reshape(-1, 4).max(1)[:len(x)]
    p = np.pad(p, (0, len(x) - len(p)))
    k = int(.004 * R)
    g = np.minimum(1, db(ceil) / np.maximum(maximum_filter1d(p, 2 * k + 1), 1e-9))
    g = np.minimum(g, uniform_filter1d(g, 2 * k + 1))
    return x * uniform_filter1d(np.minimum(g, 1), k)[:, None], g


def mix(cut, out):
    n = int(cut.end / 30 * R); meter = pyloudnorm.Meter(R)
    v, m, e = voice(cut, n), music(cut, n), effects(cut, n)[:n]
    g = 3.
    for _ in range(3):                                       # the score's own level is set in the finished film, so ask what the finish will add
        M, E = clear(cut, v, clear(cut, v, clear(cut, v, blend(v, m, e, rest=-20. - g)))); x = v + M + E; g = -14. - meter.integrated_loudness(x)
    x, _ = limit(level(x, -14.2)); x, gr = limit(level(x, -14.)); x[-int(.02 * R):] *= np.linspace(1, 0, int(.02 * R))[:, None]
    sf.write(out, x, R, subtype="PCM_24")
    c = sorted(clearance(cut, v, M + E)); d = np.array([q[0] for q in c]); t = talk(v)[:, 0]; on = np.abs(m).max(1) > 1e-4; h = 3 * R; rests = []
    for i in range(0, n - h, R):                             # three seconds at a time where nobody speaks and a cue is running
        if t[i:i + h].max() < .15 and on[i:i + h].mean() > .95: rests.append((round(i / R, 1), round(float(meter.integrated_loudness(M[i:i + h] * db(g))), 1)))
    r = dict(lufs=round(meter.integrated_loudness(x), 2), true_peak=round(20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max()), 2), most_limiting_db=round(20 * np.log10(gr.min()), 2),
             words=len(c), clearance=dict(least=float(d[0]), five_percent=float(np.percentile(d, 5)), middle=float(np.median(d)), under_12=int((d < 12).sum())), nearest=c[:8], score_in_rests=rests)
    json.dump(r, open(os.path.splitext(out)[0] + ".json", "w"), indent=1, default=float)
    print({k: q for k, q in r.items() if k != "score_in_rests"}, "score in rests", [q for _, q in rests])
    return dict(voice=v, music=M, effects=E)
