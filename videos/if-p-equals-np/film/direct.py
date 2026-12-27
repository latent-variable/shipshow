"""The directed performance: direct.txt to takes, and takes back to one file per line with word times.

  python3 direct.py jobs     write voice/run.json for ShipShow's bin/drama.py: two readings a phrase, four for those in data/more.json
  python3 direct.py join     choose a reading of each phrase, lay the silences, write voice/<line>.wav and .check
A reading chosen by ear goes in data/readings.json and wins over the choice made here. The voice comes from SHIPSHOW_LOCAL.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

H = os.path.dirname(os.path.abspath(__file__))
V, P = H + "/voice", H + "/voice/p"
BASE = "low and close to the microphone, almost under his breath"
QUICK = "low and close to the microphone, but quick and light on his feet, one thought running straight into the next"      # a fourth column in direct.txt
READ = 4
MORE = json.load(open(H + "/data/more.json")) if os.path.exists(H + "/data/more.json") else []      # phrases that get a third and fourth reading


def rows():
    o, k = [], None
    for l in open(H + "/direct.txt"):
        l = l.strip()
        if l.startswith("@"):
            k, n = l[1:], 0
        elif l and l[0] != "#":
            d, w, g, *q = [x.strip() for x in l.split("|")]
            o.append(dict(line=k, id=f"{k}.{n}", d=d, w=w, gap=float(g), quick=bool(q)))
            n += 1
    return o


def jobs():
    os.makedirs(P, exist_ok=True)
    L = os.environ["SHIPSHOW_LOCAL"]
    J = dict(voice=dict(name="fen", wav=L + "/voices/fen.wav", text=open(L + "/voices/fen.txt").read().strip()), model=dict(path=json.load(open(L + "/config.json"))["dramaModel"]), hearback=True, min=.9)
    o, prev, first = [], None, None
    for r in rows():
        told = f"[{QUICK if r['quick'] else BASE}, {r['d']}] {r['w']}"
        for k in range(READ if r['id'] in MORE else 2):
            key = json.dumps(["perf", told, "fen", 1.0, k])
            wav = f"{P}/{r['id']}-{k}.wav"
            if not (os.path.exists(wav) and os.path.exists(wav[:-4] + ".check")):      # a take cut off half way is made again
                s = [[{"w": q, "say": q} for q in x.split()] for x in re.split(r"(?<=[.?!]) ", r["w"])]
                o.append(dict(text=told, plain=r["w"], written=r["w"], wav=wav, key=key, seed=int(hashlib.sha256(key.encode()).hexdigest()[:8], 16), parts=s, after=prev, anchor=first))
        prev = f"{P}/{r['id']}-0.wav"
        first = first or prev
    J.update(jobs=o, cache=P, speed=1.0)
    json.dump(J, open(V + "/run.json", "w"), indent=1)
    print(len(rows()), "phrases,", len(o), "takes to record")


def tune(x, r):
    """Voiced pitch every 20 ms, in Hz."""
    if r > 20000:
        x, r = resample_poly(x, 1, r // 14700), r / (r // 14700)
    n, o = int(.05 * r), []
    for i in range(0, len(x) - n, int(.02 * r)):
        w = x[i:i + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .008:
            continue
        a = np.fft.irfft(abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]
        a /= a[0]
        lo, hi = int(r / 230), int(r / 60)
        k = lo + a[lo:hi].argmax()
        if a[k] > .5:
            o.append(r / k)
    return np.array(o)


def life(f):
    """How much a reading moves, in semitones, and its pace."""
    x, r = sf.read(f)
    x = x if x.ndim == 1 else x.mean(1)
    q = tune(x, r)
    st = 12 * np.log2(q / np.median(q)) if len(q) > 5 else np.zeros(2)
    return float(np.percentile(st, 90) - np.percentile(st, 10)), float(np.median(q)) if len(q) else 0., len(x) / r


def join():
    pin = json.load(open(H + "/data/readings.json")) if os.path.exists(H + "/data/readings.json") else {}      # a reading chosen by ear wins
    RB = "rubberband" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    R, by, rep = 48000, {}, []
    for r in rows():
        c = []
        for k in range(READ):
            f = f"{P}/{r['id']}-{k}.wav"
            if not os.path.exists(f):
                continue
            ck = json.load(open(f[:-4] + ".check"))
            mv, hz, d = life(f)
            wpm = len(r["w"].split()) / d * 60
            pace = min(wpm, 200) / 12 if r["quick"] else -max(0, wpm - 160) / 7
            c.append((-100 * (ck["score"] < .95) - 30 * bool(ck.get("faults")) + min(mv, 9) + pace - max(0, hz - 125) / 6, k, f, ck, mv, hz, wpm))
        if not c:
            raise SystemExit("no take of " + r["id"])
        b = max(c) if r["id"] not in pin else [x for x in c if x[1] == pin[r["id"]]][0]
        q = 1. if len(r["w"].split()) <= 3 else min(1.12, max(1., 185 / b[6])) if r["quick"] else max(.84, min(1., 145 / b[6]))                     # a light hand: stretching irons the tune out
        by.setdefault(r["line"], []).append((r, b, q))
        rep.append((r["id"], b[1], round(b[3]["score"], 2), round(b[4], 1), round(b[5]), round(b[6] * q), b[3].get("faults")))
    txt = {k: " ".join(r["w"] for r, _, _ in ps) for k, ps in by.items()}
    for k, ps in by.items():
        xs, sents, t = [], [], 0.
        for r, b, q in ps:
            tmp = f"{V}/tmp.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", b[2], "-af", (f"rubberband=tempo={q}:pitchq=quality:formant=preserved," if RB else f"atempo={q},") + f"aresample={R}", "-ac", "1", tmp], check=True)
            x, _ = sf.read(tmp)
            n = int(.012 * R)
            x[:n] *= np.linspace(0, 1, n)
            x[-n:] *= np.linspace(1, 0, n)
            for s in b[3]["timing"]["sentences"]:
                ws = [dict(w, at=round(w["at"] / q + t, 3), end=round(w["end"] / q + t, 3)) for w in s["words"]]
                if sents and not re.search(r"[.?!]$", sents[-1]["words"][-1]["w"]):
                    sents[-1]["words"] += ws
                else:
                    sents.append(dict(s, words=ws))
            xs += [x, np.zeros(int(r["gap"] * R))]
            t += len(x) / R + r["gap"]
        sf.write(f"{V}/{k}.wav", np.concatenate(xs), R, subtype="PCM_24")
        json.dump(dict(text=txt[k], score=min(b[3]["score"] for _, b, _ in ps), timing=dict(sentences=sents)), open(f"{V}/{k}.check", "w"))
        heard = " ".join(w["w"] for s in sents for w in s["words"])
        if len(heard.split()) != len(txt[k].split()):
            print("word times do not match the line:", k, len(heard.split()), len(txt[k].split()))
    if os.path.exists(V + "/tmp.wav"):
        os.remove(V + "/tmp.wav")
    json.dump(rep, open(V + "/report.json", "w"))
    print("lines", len(by), "| phrases", len(rep), "| not heard back right", [x for x in rep if x[2] < .95 or x[6]])
    print("least movement", [(x[0], x[3]) for x in sorted(rep, key=lambda x: x[3])[:10]])
    print("fastest", [(x[0], x[5]) for x in sorted(rep, key=lambda x: -x[5])[:10]])
    print("voice total", round(sum(sf.info(f"{V}/{k}.wav").duration for k in by)), "s")


if __name__ == "__main__":
    dict(jobs=jobs, join=join)[sys.argv[1]]()
