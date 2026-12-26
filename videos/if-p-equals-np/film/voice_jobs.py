"""One take per paragraph of harvest-script.md, for ShipShow's bin/drama.py: fen, speed 1.0."""
import json,hashlib,re,os
H=os.environ["SHIPSHOW_LOCAL"]; D=os.path.dirname(os.path.abspath(__file__))+"/voice"
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","harvest-script.md")
style=re.sub(r"^\[|\]$","",open(H+"/voices/fen.style").read().strip())
mood={"0":"low, dry and quiet, telling a true story late at night, in no hurry","1":"low and dry, precise, faintly amused","2":"low and grave, close to the microphone, unhurried","3":"low, level and serious, letting each sentence land","4":"dry, quick, deadpan","5":"low, quiet, almost flat, leaving space"}
say={"NP":"N P","P":"P","LB":"L B","NSA":"N S A","$":"$"}
jobs=[];prev=None;lines=[]
for sec in re.split(r"\n## ",open(S).read().split("## Notes for")[0])[1:]:
    k=sec[0]
    if not k.isdigit(): continue
    for i,t in enumerate([l[2:].replace(" [F]","").strip() for l in sec.split("\n") if l.startswith("> ")]):
        id=f"{k}-{i+1:02d}"; lines.append((id,t))
        told=f"[{style}, {mood[k]}] {t}"; key=json.dumps(["harvest",told,"fen",1.0])
        parts=[[{"w":w,"say":w} for w in s.split()] for s in re.split(r"(?<=[.?!]) ",t)]
        jobs.append(dict(text=told,plain=t,written=t,wav=f"{D}/{id}.wav",key=key,seed=int(hashlib.sha256(key.encode()).hexdigest()[:8],16),parts=parts,after=prev,anchor=f"{D}/0-01.wav" if prev else None)); prev=f"{D}/{id}.wav"
json.dump(dict(speed=1.0,voice=dict(name="fen",wav=H+"/voices/fen.wav",text=open(H+"/voices/fen.txt").read().strip()),model=dict(path=json.load(open(H+"/config.json"))["dramaModel"]),cache=D,hearback=True,min=0.95,jobs=jobs),open(D+"/jobs.json","w"),indent=1)
json.dump(lines,open(D+"/lines.json","w"),indent=1); print(len(jobs))
