"""python3 srt_join.py out.srt section...   one subtitle file for the joined film, for YouTube's own captions"""
import re,subprocess,sys
o,n,t=[],0,0.
def f(x):
    n=round(x*1000); return f"{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}"
g=lambda q:sum(float(a)*b for a,b in zip(q.replace(",",".").split(":"),(3600,60,1)))
for s in sys.argv[2:]:
    for b in re.split(r"\n\s*\n",open(f"out/{s}.srt").read().strip()):
        l=b.split("\n"); a,z=l[1].split(" --> "); n+=1; o.append(f"{n}\n{f(g(a)+t)} --> {f(g(z)+t)}\n"+"\n".join(l[2:]))
    t+=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out/{s}.mp4"],capture_output=True,text=True).stdout)
open(sys.argv[1],"w").write("\n\n".join(o)+"\n"); print(n,"captions, last ends",o[-1].split("\n")[1])
