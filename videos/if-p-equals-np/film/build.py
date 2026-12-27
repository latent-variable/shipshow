"""python3 build.py [draft|final] [shot ids...]    draws what changed, conforms to the cut list, mixes, writes out/"""
import glob
import hashlib
import importlib
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
from kit.cross import KEYS as CROSS, cross  # noqa: E402
from kit.cut import Cut, FPS  # noqa: E402

FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]


def sources(s):
    """A shot depends on its own file, the kit, and any still it names."""
    mods = {s["make"]} | {v["make"] for v in s.get("args", {}).values() if isinstance(v, dict) and "make" in v}
    if "drawer" in mods or "towers" in mods:
        mods.add("cipher")
    f = ["shots/" + m + ".py" for m in mods] + ["kit/gl.py", "kit/common.glsl", "kit/look.py", "kit/typeset.py"]
    for k in ("still", "file"):
        if s.get("args", {}).get(k):
            f.append(os.path.expandvars(s["args"][k]))
    f += sorted({"kit/riso.py"} & {"kit/riso.py" for m in mods if "kit.riso" in open("shots/" + m + ".py").read()})
    return f


def key(s, size, spp):
    h = hashlib.sha256(json.dumps([s["make"], s.get("args"), s["f1"] - s["f0"], size, spp], sort_keys=True).encode())
    if s.get("cap"): h.update(json.dumps([s["cap"], s.get("foot")]).encode()); h.update(open("kit/caption.py", "rb").read())
    if any(k in s for k in CROSS): h.update(json.dumps([s.get(k) for k in CROSS]).encode()); h.update(open("kit/cross.py", "rb").read())
    for f in sorted(sources(s)):
        h.update(open(f, "rb").read())
    return h.hexdigest()[:12]


def draw(s, size, spp):
    out = f"cache/{s['id']}-{key(s, size, spp)}.mkv"
    if os.path.exists(out):
        return s["id"], out, "kept"
    from kit.look import finish
    import numpy as np
    w, h = size
    shot = importlib.import_module("shots." + s["make"]).Shot(w, h, s.get("args", {}))
    tmp = out + ".part.mkv"
    p = subprocess.Popen(FF + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "9", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "3", tmp], stdin=subprocess.PIPE)
    from kit.caption import Caption
    cap = Caption(w, h, s.get("cap", []), s.get("foot", False))
    off = s.get("args", {}).get("offset", 0) if s["make"] == "field" else 0
    for i in range(s["f1"] - s["f0"]):
        x = shot.frame(i / FPS + off, 1 / FPS, spp, s["f0"] + i)
        x = x if x.dtype == np.uint8 else finish(x, s["f0"] + i, **shot.look)
        p.stdin.write(cap.on(cross(x, s, i / FPS, (s["f1"] - s["f0"]) / FPS), i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    os.replace(tmp, out)
    return s["id"], out, "drawn"


def main():
    os.makedirs('out', exist_ok=True)
    os.makedirs('cache', exist_ok=True)
    a = sys.argv[1:]
    final = "draft" not in a
    for x in [x for x in a if x.endswith(".toml")]:
        os.environ["CUT"] = x; a.remove(x)
    ids = [x for x in a if x not in ("draft", "final")]
    cut = Cut()
    import fcntl
    lock = open(f"cache/{cut.d['film'].get('out', 'opening')}.lock", "w")             # two builds of one film would write over each other
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit("this film is already being built")
    size = cut.d["film"]["size"] if final else [960, 540]
    spp = cut.d["film"].get("samples", 128) if final else 32
    shots = [s for s in cut.shots if not ids or s["id"] in ids]
    n = lambda s: min(spp, s.get("samples", spp))
    with ProcessPoolExecutor(3) as ex:
        done = {}
        for f in [ex.submit(draw, s, size, n(s)) for s in shots]:
            i, p, how = f.result()
            done[i] = p
            print(i, how, flush=True)
    if ids:
        return
    tag = cut.d["film"].get("out", "")
    lst, wav = f"cache/list{tag}.txt", f"cache/mix{tag}.wav"
    open(lst, "w").write("".join(f"file '{os.path.abspath(done[s['id']])}'\n" for s in cut.shots))
    import sound
    sound.mix(cut, wav)
    name = "out/" + cut.d["film"].get("out", "cold-open") + ("" if final else "-draft")
    enc = ["-c:v", "libx264", "-preset", "medium" if final else "veryfast", "-crf", "18" if final else "20", "-maxrate", "32M", "-bufsize", "48M", "-pix_fmt", "yuv420p", "-threads", "6", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart"]
    subprocess.run(FF + ["-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", *enc, name + ".mp4"], check=True)
    import subs                                              # the words go beside the film, not on it
    subs.srt(cut, name + ".srt")
    if final:
        import credits
        credits.write(cut, "out/credits.json" if "out" not in cut.d["film"] else name + "-credits.json")


if __name__ == "__main__":
    main()
