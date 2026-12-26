"""The silences between voice lines, and what fills them.   python3 gaps.py cut.toml [min seconds]"""
import sys
from kit.cut import Cut

c = Cut(sys.argv[1]); m = float(sys.argv[2]) if len(sys.argv) > 2 else 1.4; prev, last = 0, "open"; print("==", sys.argv[1], round(c.end / 30, 1))
for k, v in sorted(c.voice.items(), key=lambda q: q[1]["at"] + q[1]["words"][0]["at"]) + [("END", dict(at=c.end / 30, words=[dict(at=0, end=0)]))]:
    a = v["at"] + v["words"][0]["at"]
    if a - prev >= m: print(f"{last} > {k}: {a - prev:.1f}", [f"{s['id']}:{(min(s['f1'] / 30, a) - max(s['f0'] / 30, prev)):.1f}" for s in c.shots if s["f1"] / 30 > prev and s["f0"] / 30 < a])
    w = v["words"]
    for p, q in zip(w, w[1:]):
        if q["at"] - p["end"] > m: print(f"   inside {k} after '{p['w']}': {q['at'] - p['end']:.1f}")
    prev, last = v["at"] + w[-1]["end"], k
