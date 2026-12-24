"""'잘못 고르면' 1편 재료: 새벽 3시 아파트 경비실. 단위는 미터. 보는 사람이 경비원이고 +y 를 본다"""
from ep5_kit import *
import glob
HX=-1.18   # 복도와 승강기의 가운데
PEN=next(iter(glob.glob(os.path.dirname(os.path.abspath(__file__))+"/NanumPen*.ttf")+glob.glob("/usr/share/fonts/truetype/nanum/NanumPen*.ttf")),FONT)
def mats1():
    M=C.mat
    return dict(wall=M("벽",(.30,.33,.28),.85,var=.14,bump=.25,bscale=30),low=M("벽아래",(.085,.13,.115),.55,var=.12,bump=.15,bscale=30),floor=M("바닥",(.12,.115,.10),.22,var=.18,bump=.08,bscale=9),desk=M("책상",(.16,.075,.032),.42,coat=.3,var=.22,bump=.12,bscale=14),steel=M("쇠",(.38,.40,.42),.32,.9,var=.08),dark=M("어두운틀",(.03,.032,.035),.5),plast=M("인터폰",(.62,.58,.46),.45,var=.06),plast2=M("수화기",(.52,.48,.38),.4,var=.05),scr=M("화면틀",(.008,.009,.010),.25),red=M("빨강불",(1.,.035,.015),emit=9.,var=0.),redo=M("빨강꺼짐",(.12,.01,.008),.4),grn=M("초록불",(.05,1.,.35),emit=2.2,var=0.),crt=M("감시화면",(.35,.62,.55),emit=.55,var=.5,bscale=8),paper=M("종이",(.80,.75,.60),.9,var=.06),ink=M("먹",(.012,.012,.03),.8),inkr=M("붉은먹",(.42,.015,.01),.8),btn=M("단추",(.74,.72,.64),.4),lamp=M("형광등",(.75,1.,.90),emit=6.,var=0.),door=M("승강기문",(.30,.31,.32),.30,.95,var=.10,bump=.06,bscale=6),ceil=M("천장",(.35,.37,.34),.9))
def lab(t,size,m,at,rot=(PI/2,0,0),align="CENTER",pen=False,ex=.0008):
    o=text(t,size,m,align,ex)
    if pen: o.data.font=bpy.data.fonts.load(PEN,check_existing=True)
    o.matrix_basis=T(*at)@Euler(rot).to_matrix().to_4x4();return o
def room(m):
    Y=1.60
    # 앞벽: 유리창 구멍 x -1.12..-.10, z 1.02..2.02
    for c,d in(((-1.46,Y+.06,1.3),(.68,.12,2.6)),((.80,Y+.06,1.3),(1.80,.12,2.6)),((-.61,Y+.06,.51),(1.02,.12,1.02)),((-.61,Y+.06,2.31),(1.02,.12,.58))): box(c,d,m["wall"],bv=.0)
    box((0,Y-.004,.45),(3.6,.012,.90),m["low"],bv=0)
    for x in(-1.12,-.10,-.61): box((x,Y,1.52),(.045,.16,1.04),m["steel"],bv=.004)
    for z in(1.02,2.02): box((-.61,Y,z),(1.06,.16,.045),m["steel"],bv=.004)
    for s in(-1.8,1.7): box((s,0,1.3),(.1,3.4,2.6),m["wall"],bv=0)
    box((0,0,2.62),(3.6,3.4,.06),m["ceil"],bv=0);box((0,0,-.03),(3.6,3.4,.06),m["floor"],bv=0)
    box((0,1.18,.74),(3.0,.84,.045),m["desk"],bv=.008)
def hall(m,n=5):
    """창 너머 복도와 맨 끝 승강기"""
    y0,y1=1.72,7.6;cx=HX
    for s in(-1,1):
        box((cx+s*1.25,(y0+y1)/2,1.3),(.1,y1-y0,2.6),m["wall"],bv=0);box((cx+s*1.195,(y0+y1)/2,.45),(.012,y1-y0,.9),m["low"],bv=0)
        for k in range(3): 
            y=2.6+k*1.75;box((cx+s*1.19,y,1.03),(.03,.98,2.06),m["dark"],bv=.01);box((cx+s*1.17,y,1.02),(.03,.88,1.98),m["steel"],bv=.01)
    box((cx,(y0+y1)/2,-.03),(2.6,y1-y0,.06),m["floor"],bv=0);box((cx,(y0+y1)/2,2.62),(2.6,y1-y0,.06),m["ceil"],bv=0);box((cx,y1,1.3),(2.6,.1,2.6),m["wall"],bv=0)
    box((cx,y1-.06,1.08),(1.22,.06,2.16),m["dark"],bv=.01)
    for s in(-1,1): box((cx+s*.262,y1-.10,1.05),(.515,.03,2.06),m["door"],bv=.004)
    box((cx,y1-.08,2.32),(.44,.04,.20),m["scr"],bv=.01)
def phone(m,x=.20,z=1.34,ring=True):
    """층 단추가 달린 옛날 경비실 인터폰"""
    Y=1.585;box((x,Y-.03,z),(.50,.07,.62),m["plast"],bv=.018);box((x+.085,Y-.072,z+.215),(.285,.014,.125),m["scr"],bv=.006)
    lab("13층",.098,m["red"] if ring else m["redo"],(x+.085,Y-.081,z+.213))
    k=0
    for r in range(4):
        for c_ in range(3):
            k+=1;q=(x-.018+c_*.103,Y-.075,z+.085-r*.092);box(q,(.074,.022,.058),m["btn"],bv=.007);lab(str(k),.036,m["ink"],(q[0],q[1]-.012,q[2]))
    # 수화기
    a=x-.165;box((a,Y-.085,z),(.062,.05,.44),m["plast2"],bv=.02)
    for s in(-1,1): ball((a,Y-.10,z+s*.185),.5,m["plast2"],(.098,.10,.125),40)
    t=np.linspace(0,1,900);L=[(a-.02+.10*math.sin(PI*u)+.013*math.cos(u*150),Y-.10-.10*math.sin(PI*u)+.013*math.sin(u*150),z-.24-.33*math.sin(PI*u*.93)) for u in t];K.cords("줄",[L],.0045,m["dark"],res=2)
    ball((x-.02+.24,Y-.075,z-.262),.014,m["red"] if ring else m["redo"],(1,.6,1),16)
RULES=["13층에서 오면 받지 마세요","지하에 불이 하나면 들어가지 마세요","승강기가 비어서 두 번 서면 계단으로","옥상 문이 잠겨 있으면 그냥 두세요","화면에 내가 보이면 끄세요"]
def note(m,at=(.10,1.02,.7665),a=.10,sc=1.):
    """책상에 놓인 규칙 종이"""
    def f():
        box((0,0,0),(.30,.40,.0015),m["paper"],bv=0);lab("근무 규칙",.042,m["ink"],(0,.150,.0014),(0,0,0),pen=True,ex=0)
        for k,s in enumerate(RULES): lab(f"{k+1}. {s}",.0225 if k else .0245,m["ink"],(-.135,.095-k*.052,.0014),(0,0,0),"LEFT",True,0)
    e,_=grp(f);e.matrix_basis=T(*at)@Rz(a)@Matrix.Scale(sc,4);return e
def cctv(m,x=-.98,y=1.30,z=.77):
    for k,(dx,dz) in enumerate(((0,0),)): box((x,y,z+.17),(.42,.30,.32),m["dark"],bv=.02);box((x,y-.152,z+.18),(.35,.006,.25),m["crt"],bv=.004)
    for a in(-.0,): box((x,y-.157,z+.18),(.006,.004,.25),m["scr"],bv=0);box((x,y-.157,z+.18),(.35,.004,.006),m["scr"],bv=0)
def lights(ring=1.):
    L=C.light
    L("AREA",(.2,.2,2.5),7.,(.70,1.,.88),.5,(.2,1.2,.8));L("AREA",(HX,6.3,2.5),20.,(.62,1.,.86),.6,(HX,7.2,0));L("AREA",(HX,3.4,2.5),1.6,(.62,1.,.86),.5,(HX,3.4,0))
    L("POINT",(.31,1.38,1.55),1.9*ring,(1.,.05,.03),.04);L("POINT",(-.98,1.0,.98),.9,(.45,.85,.75),.12)
