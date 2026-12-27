"""새 판 나머지 장면(입체). python sc.py 나갈폴더 장면 장번호|시작-끝 [표본] [크기%] [건너뛰기]"""
import sys,os,json,time
HERE=os.path.dirname(os.path.abspath(__file__));_o,SCN,_f=sys.argv[1:4];_r=sys.argv[4:6];_st=int(sys.argv[6]) if len(sys.argv)>6 else 1
sys.argv=["lift3.py",_o+"/"+SCN,_f]+_r
_s=open(HERE+"/lift3.py").read().split("CUT=[0,")[0]
_s=_s.replace("base=np.array([.30,.31,.32]);mk=np.array([1.,.55,.02])","base=np.array(RB);mk=np.array(RK)").replace('OD="/tmp/claude-0/s/884718978746/scratchpad/sk/o/"','OD=os.environ.get("LIFT_IMG","/tmp/claude-0/s/884718978746/scratchpad/sk/o")+"/"')
RB=[.30,.31,.32];RK=[1.,.55,.02]
import time,json;exec(_s);exec(open(HERE+"/man.py").read());exec(open(HERE+"/shots2.py").read())
Q=json.load(open(HERE+"/cue.json"))[SCN];step=globals()["s_"+SCN](Q)
for f in FR[::_st]:
    p=f"{out}/{f:04d}.png"
    if os.path.exists(p): continue
    t=time.time();step(f/FPS,f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print(SCN,f,round(time.time()-t,1),"초",flush=True)
