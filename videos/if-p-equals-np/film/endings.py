"""Puts back phrase endings that ShipShow's voice step trimmed off before D123, without moving a word or a picture.

  $SHIPSHOW/.venv-drama/bin/python endings.py decode   every take again, whole, from the codes saved beside it: voice/raw/
  python3 endings.py                                   each kept reading laid from its whole decode: voice/whole/<line>.wav and .check
Then set voice = "voice/whole" in the cut lists. Its extra sound falls into the silence around it; "ring" in the .check says how
long a phrase sounds on after its last word's time, so the mix keeps clear of it. Takes made since D123 do not need this.
"""
import glob, json, os, subprocess, sys, time
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
import direct
R = 48000


def decode():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../bin"))
    import mlx.core as mx, drama, voiceturn
    from mlx_audio.tts.utils import load_model
    os.makedirs("voice/raw", exist_ok=True); mx.set_cache_limit(2 * 1024 ** 3); voiceturn.take("whole endings")
    free = drama.available_gb()
    if free is not None and free < drama.NEED_GB: raise SystemExit(f"only {free:.0f} GB free")
    m = load_model(json.load(open("voice/run.json"))["model"]["path"])
    for f in sorted(glob.glob("voice/p/*.turns.npz")):
        z = np.load(f); assert bool(z["single"]), f + " is more than one chunk"
        m.codec.reset_streaming_state(); c = mx.array(z["last_codes"])
        a = m._result([c[:, k] for k in range(c.shape[1])], 0, time.perf_counter(), False, True).audio
        sf.write("voice/raw/" + os.path.basename(f)[:-10] + ".wav", np.asarray(a, dtype=np.float32).reshape(-1), m.sample_rate, subtype="FLOAT"); mx.clear_cache()

def old_length(f, q):                      # the slowing step dropped a sliver as well, so ask it what it really gave
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", f"atempo={q},aresample={R}", "-ac", "1", "-f", "f32le", "pipe:1"], capture_output=True, check=True).stdout
    return len(o) // 4

def tempo(x, r, q):
    o = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(r), "-ac", "1", "-i", "pipe:0", "-af", f"apad=pad_dur=0.6,atempo={q},aresample={R}", "-ac", "1", "-f", "f32le", "pipe:1"], input=x.astype("f4").tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(o, "f4").astype("f8")

def whole(a):
    from scipy.signal import fftconvolve
    r, k = a; f = f"{r['id']}-{k}"
    x, s = sf.read(f"voice/p/{f}.wav"); y, s2 = sf.read(f"voice/raw/{f}.wav"); assert s == s2
    a = max(0, int(abs(fftconvolve(y, x[::-1], "full")).argmax()) - len(x) + 1); m = y[a:a + len(x)]
    g = (x[:len(m)] @ m) / (m @ m); n = len(r["w"].split()); q = max(.84, min(1., 145 / (n / (len(x) / s) * 60))) if n > 3 else 1.
    z = tempo(g * y, s, q); z = z[:int(len(y) / s / q * R)].copy(); o, i = int(.05 * R), int(.012 * R)
    z[:i] *= np.linspace(0, 1, i); z[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    return dict(z=z, lead=a / s / q, was=old_length(f"voice/p/{f}.wav", q), ring=0.) | dict(end=(len(y) - a) / s / q)

if __name__ == "__main__":
    if sys.argv[1:] == ["decode"]: decode(); raise SystemExit
    os.makedirs("voice/whole", exist_ok=True)
    kept = {r[0]: r[1] for r in json.load(open("voice/report.json"))}; rows = direct.rows()
    with ThreadPoolExecutor(6) as e: P = list(e.map(whole, [(r, kept[r["id"]]) for r in rows]))
    lines = {}
    for r, p in zip(rows, P): lines.setdefault(r["line"], []).append((r, p))
    total = 0
    for k, ps in lines.items():
        old, _ = sf.read(f"voice/{k}.wav"); out = np.zeros(len(old) + R); c = json.load(open(f"voice/{k}.check")); ws = [w for s in c["timing"]["sentences"] for w in s["words"]]; t = 0; j = 0
        for n, (r, p) in enumerate(ps):
            p["ring"] = p["end"] - p["was"] / R
            i = t - int(p["lead"] * R); z = p["z"]
            if i < 0: z = z[-i:].copy(); z[:576] *= np.linspace(0, 1, 576); i = 0
            assert n == 0 or p["lead"] < ps[n - 1][0]["gap"] - ps[n - 1][1]["ring"], r["id"]
            out[i:i + len(z)] += z; j += len(r["w"].split()); ws[j - 1]["ring"] = round(max(0, t / R + p["end"] - ws[j - 1]["end"]), 3)
            t += p["was"] + int(r["gap"] * R)
        assert j == len(ws) and abs(t - len(old)) <= 2, (k, t - len(old)); total = max(total, abs(t - len(old)) / R)
        out = out[:max(len(old), int((ws[-1]["end"] + ws[-1]["ring"]) * R) + 1)]
        sf.write(f"voice/whole/{k}.wav", out, R, subtype="PCM_24"); json.dump(c, open(f"voice/whole/{k}.check", "w"))
    print(len(lines), "lines; longest timing difference", round(total, 4), "s; least pause left", sorted((round(r["gap"] - p["ring"], 2), r["id"]) for r, p in zip(rows, P) if r["gap"])[:6])
