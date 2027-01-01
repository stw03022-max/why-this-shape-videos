import re,glob,shutil,os
R="/home/user/why-this-shape-videos/ep11/";H={}
for f in("hear.log","hear2.log"):
    for l in open(f):
        m=re.match(r"v(\d+)_(\d+)\.wav ([\d.]+)",l)
        if m:H[int(m[1]),int(m[2])]=float(m[3])
B={}
for f in sorted(glob.glob("v_*.log"))+["v1b.log","v3b.log"]:
    for l in open(f):
        m=re.match(r"(\d+) (\d+) 통과 ([\d.]+) ([\d.]+) ([\d.]+) 길이 ([\d.]+) 높낮이 ([\d.]+)",l)
        if not m: continue
        i,s=int(m[1]),int(m[2]);so,dr,la,d,p=map(float,m.groups()[2:])
        if i==1 and f!="v1b.log": continue
        h=H.get((i,s),0)
        if h<(.95 if i==2 else 1): continue
        B.setdefault(i,[]).append((min(so,.12)*40+min(p,14)*.25-dr*.06,s,so,dr,p,d))
for i in range(11): b=max(B[i]);shutil.copy(f"v/v{i}_{b[1]}.wav",R+f"voice/v{i}.wav");print(i,len(B[i]),b[1:])
