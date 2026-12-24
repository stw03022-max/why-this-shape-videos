"""'잘못 고르면' 이상한 공간 후보 3곳: 물 찬 교실, 끝없는 마트, 역이 없는 지하철. python hr2_rooms.py 곳 나올.png 너비 표본 실수"""
from hr1_kit import *
M=C.mat
def boxes(L,m,name="상자들"):
    """(가운데, 크기) 목록을 한 덩어리로"""
    if not L: return
    c=np.array([a for a,_ in L],float)[:,None];d=np.array([b for _,b in L],float)[:,None]/2;P=np.array([(a,b,e) for a in(-1,1) for b in(-1,1) for e in(-1,1)])[None];F=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);n=len(L);return K.mesh(name,(c+d*P).reshape(-1,3),(F[None]+8*np.arange(n)[:,None,None]).reshape(-1,4),m,smooth=False)
def cans(L,m,n=12):
    """(바닥 가운데, 반지름, 높이) 목록을 한 덩어리로"""
    if not L: return
    a=np.arange(n)*2*PI/n;V_=[];F=[]
    for i,(c,r_,h) in enumerate(L):
        for z,k in((0,1.),(h*.86,1.),(h,.72)): V_+=[(c[0]+r_*k*math.cos(q),c[1]+r_*k*math.sin(q),c[2]+z) for q in a]
        o=i*3*n;F+=[(o+l*n+j,o+l*n+(j+1)%n,o+(l+1)*n+(j+1)%n,o+(l+1)*n+j) for l in(0,1) for j in range(n)]+[(o+2*n,o+2*n+3,o+2*n+6,o+2*n+9)]
    return K.mesh("통",V_,F,m)
def world(col,k=1.):
    W=bpy.context.scene.world or bpy.data.worlds.new("w");bpy.context.scene.world=W;W.use_nodes=True;b=W.node_tree.nodes["Background"];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=k
def num(t,at,col,rot=(PI/2,0,0),s=.30,e=3.):
    m=M("번호"+t,col,emit=5.,var=0.);lab(t,s,m,at,rot,ex=.01);n=Euler(rot).to_matrix()@V((0,0,.18));C.light("POINT",V(at)+n,e,col,.08)
R1=(1.,.10,.06);G2=(.10,.95,.55)
def school():
    wall=M("교실벽",(.74,.76,.68),.8,var=.14,bump=.2,bscale=20);low=M("교실아래",(.10,.20,.19),.5,var=.14);wood=M("책상나무",(.42,.23,.09),.4,coat=.4,var=.18);st=M("쇠다리",(.20,.22,.24),.35,.9);bd=M("칠판",(.018,.065,.045),.75,var=.20,bump=.05);ch=M("분필",(.88,.90,.84),.9,emit=.35,var=.10);fr=M("창틀",(.30,.32,.31),.5);dr=M("앞문",(.34,.17,.07),.45,var=.16);ce=M("교실천장",(.80,.82,.78),.9,var=.08);drk=M("검정",(.006,.008,.010),.6)
    X,Y,H=3.,7.4,3.1
    box((0,Y+.05,H/2),(2*X,.1,H),wall,bv=0);box((X+.05,Y/2-1,H/2),(.1,Y+4,H),wall,bv=0)
    boxes([((-X-.05,Y/2-1,.45),(.1,Y+4,.9)),((-X-.05,Y/2-1,2.85),(.1,Y+4,.5))]+[((-X-.05,y,1.75),(.1,.35,1.8)) for y in(-1.1,1.1,3.3,5.5,7.35)],wall)
    boxes([((-X,y,1.75),(.09,.05,1.75)) for y in(0,2.2,4.4,6.45)]+[((-X,Y/2-1,z),(.09,Y+4,.05)) for z in(.92,1.75,2.58)],fr)
    # 천장: 가운데에 구멍
    hx,hy,q=.62,4.25,.46
    boxes([((0,(hy-q-3)/2,H+.05),(2*X,hy-q+3,.1)),((0,(hy+q+Y)/2,H+.05),(2*X,Y-hy-q,.1)),(((-X+hx-q)/2,hy,H+.05),(hx-q+X,2*q,.1)),(((X+hx+q)/2,hy,H+.05),(X-hx-q,2*q,.1))],ce)
    glow=M("위빛",(1.,.82,.50),emit=7.,var=0.);box((hx,hy,H+.9),(2*q,2*q,.02),glow,bv=0);boxes([((hx+s*q,hy,H+.45),(.03,2*q,.9)) for s in(-1,1)]+[((hx,hy+s*q,H+.45),(2*q,.03,.9)) for s in(-1,1)],wall)
    K.cords("사다리",[[(hx+s*.20,hy-.28,.2),(hx+s*.20,hy-.28,H+.7)] for s in(-1,1)]+[[(hx-.20,hy-.28,z),(hx+.20,hy-.28,z)] for z in np.arange(.4,H+.6,.30)],.018,st,res=3)
    e,_=grp(lambda:box((0,-q,0),(2*q,2*q,.05),dr,bv=.01));e.matrix_basis=T(hx,hy+q,H)@Matrix.Rotation(1.25,4,"X")
    C.light("AREA",(hx,hy,H+.8),46.,(1.,.80,.48),.7,(hx,hy,0))
    # 칠판과 글
    box((-.75,Y-.03,1.86),(3.2,.05,1.25),bd,bv=.01);boxes([((-.75,Y-.05,z),(3.3,.07,.05)) for z in(1.22,2.50)],wood)
    for k,(t,z) in enumerate((("종이 치면 움직인다",2.25),("앞문은 거짓말을 한다",1.91),("나가려면",1.55))): lab(t,.30,ch,(-2.20,Y-.062,z),align="LEFT",pen=True,ex=0)
    K.cords("분필자국",[[(-1.28,Y-.064,1.52),(-1.05,Y-.064,1.50),(-.75,Y-.064,1.38),(-.62,Y-.064,1.20)]],.009,ch,res=3)
    # 앞문
    box((1.75,Y-.02,1.05),(1.06,.08,2.14),drk,bv=.01);box((1.72,Y-.06,1.04),(.96,.06,2.04),dr,bv=.012);box((1.72,Y-.10,1.62),(.50,.02,.42),M("문유리",(.02,.05,.06),.1),bv=0);ball((1.36,Y-.13,1.0),.035,st)
    num("1",(1.74,Y-.09,2.36),R1,s=.40,e=1.);num("2",(hx-q-.30,hy-q,H-.24),G2,s=.40,e=.7)
    # 책상과 걸상: 물에 반쯤 잠김
    g=np.random.default_rng(3);wz=.58
    for i,x in enumerate((-2.0,-.75,1.85)):
        for j,y in enumerate((2.0,3.5,5.1)):
            if x<-.7 and x>-.8 and y==2.0: continue
            def f(): box((0,0,.72),(.62,.42,.03),wood,bv=.008);boxes([((a*.28,b*.18,.36),(.025,.025,.72)) for a in(-1,1) for b in(-1,1)]+[((0,0,.60),(.56,.36,.02))],st);box((0,-.50,.44),(.38,.36,.025),wood,bv=.008);box((0,-.67,.74),(.38,.02,.24),wood,bv=.008)
            e,_=grp(f);e.matrix_basis=T(x+g.uniform(-.1,.1),y+g.uniform(-.1,.1),g.uniform(-.03,.05))@Rz(g.uniform(-.35,.35))@Ry(g.uniform(-.05,.05))
    e,_=grp(lambda:(box((0,0,0),(.40,.36,.03),wood,bv=.008),boxes([((a*.17,b*.15,-.2),(.022,.022,.4)) for a in(-1,1) for b in(-1,1)],st)));e.matrix_basis=T(-.35,2.35,.62)@Euler((1.9,.3,.5)).to_matrix().to_4x4()
    paper=M("뜬종이",(.80,.78,.70),.9)
    for k in range(9): box((g.uniform(-1.8,2.),g.uniform(1.4,6.3),wz+.006),(.21,.29,.002),paper,(0,0,g.uniform(0,6)),0)
    # 물
    n=90;xs=np.linspace(-X,X,n);ys=np.linspace(-1.,Y,n);xx,yy=np.meshgrid(xs,ys,indexing="ij");zz=wz+.006*np.sin(xx*5+yy*2.3)+.005*np.sin(yy*7-xx*3.1);I=np.arange(n*n).reshape(n,n);K.mesh("물",np.stack((xx,yy,zz),-1).reshape(-1,3),np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4),C.water("교실물",(.30,.62,.64),.16,.18));box((0,Y/2-1,-.05),(2*X,Y+4,.1),low,bv=0)
    # 창밖 바다와 고래
    sea=bpy.data.materials.new("바다");sea.use_nodes=True;nn,l=sea.node_tree.nodes,sea.node_tree.links;nn.clear();tc=nn.new("ShaderNodeNewGeometry");sp=nn.new("ShaderNodeSeparateXYZ");l.new(tc.outputs["Position"],sp.inputs[0]);mr=nn.new("ShaderNodeMapRange");mr.inputs[1].default_value=-4;mr.inputs[2].default_value=9;l.new(sp.outputs[2],mr.inputs[0]);cr=nn.new("ShaderNodeValToRGB");cr.color_ramp.elements[0].color=(.002,.022,.045,1);cr.color_ramp.elements[1].color=(.05,.50,.62,1);l.new(mr.outputs[0],cr.inputs[0]);em=nn.new("ShaderNodeEmission");em.inputs[1].default_value=2.6;l.new(cr.outputs[0],em.inputs[0]);o=nn.new("ShaderNodeOutputMaterial");l.new(em.outputs[0],o.inputs[0])
    K.mesh("바다",[(-16,-4,-8),(-16,50,-8),(-16,50,16),(-16,-4,16)],[(0,1,2,3)],sea,smooth=False);wh=M("고래",(.006,.03,.045),.9,var=0.)
    for y in(1.1,3.3,5.4): C.light("AREA",(-X-.4,y,1.9),95.,(.50,.92,.97),1.5,(1.,y,.6))
    C.light("AREA",(.4,-.4,2.9),60.,(.80,.97,.95),1.4,(-.4,6.,1.4))
    world((.13,.21,.21));cam((.10,-1.15,1.62),(-.62,7.4,1.80),22.5,sh=.0)
def mart():
    g=np.random.default_rng(8);wh=M("선반",(.62,.63,.62),.4,.3,var=.05);fl=M("마트바닥",(.55,.56,.54),.12,var=.08);ce=M("마트천장",(.62,.64,.62),.9);lt=M("마트등",(.90,1.,.95),emit=8.,var=0.);off=M("꺼진등",(.10,.11,.11),.5)
    cols=[M(f"물건{k}",c,.45,var=.05) for k,c in enumerate(((.62,.05,.04),(.75,.42,.03),(.06,.22,.45),(.70,.68,.60),(.08,.33,.14),(.35,.07,.28)))];Ls=[[] for _ in cols];Cy=[[] for _ in cols];S_=[];W_=1.30
    for s in(-1,1):
        for y in np.arange(-1,46,1.2):
            S_+=[((s*(W_+.62),y,z),(.03,1.18,.03+0)) for z in(0,)]
            for z in(.12,.55,.95,1.35,1.75): S_.append(((s*(W_+.28),y,z),(.56,1.18,.03)))
            S_.append(((s*(W_+.28),y-.59,1.05),(.56,.025,2.1)))
            for z,h in((.12,.38),(.55,.36),(.95,.36),(1.35,.36),(1.75,.42)):
                q=y-.55
                while q<y+.42:
                    k=int(g.integers(6));kl=int(g.integers(6));w=float(g.uniform(.10,.24));hh=float(g.uniform(.30,.86))*h;rd=g.random()<.42
                    for _ in range(int(g.integers(2,5))):
                        if q+w>y+.57: break
                        if g.random()>.09:
                            if rd: Cy[k].append(((s*(W_+.12),q+w/2,z+.015),min(w,.13)*.46,hh));Cy[kl].append(((s*(W_+.12),q+w/2,z+.015+hh*.30),min(w,.13)*.475,hh*.38))
                            else: Ls[k].append(((s*(W_+.14),q+w/2,z+.015+hh/2),(.22,w*.94,hh)));Ls[kl].append(((s*(W_+.026),q+w/2,z+.015+hh*.56),(.008,w*.70,hh*.36)))
                        q+=w+.004
                    q+=.012
    boxes(S_,wh);[boxes(a,b) for a,b in zip(Ls,cols)];[cans(a,b) for a,b in zip(Cy,cols)]
    boxes([((s*(W_+.60),22,1.1),(.03,48,2.2)) for s in(-1,1)],wh)
    # 바닥: 가운데 구멍
    hy=4.6;q=.50;boxes([((0,(hy-q-3)/2,-.05),(5,hy-q+3,.1)),((0,(hy+q+60)/2,-.05),(5,60-hy-q,.1)),((-1.6,hy,-.05),(2.2,2*q,.1)),((1.6,hy,-.05),(2.2,2*q,.1))],fl);boxes([((0,25,3.35),(6,58,.1))],ce)
    dk=M("구멍속",(.05,.06,.06),.9);boxes([((s*q,hy,-1.),(.03,2*q,1.9)) for s in(-1,1)]+[((0,hy+s*q,-1.),(2*q,.03,1.9)) for s in(-1,1)],dk);stl=M("맨홀쇠",(.25,.27,.28),.4,.9);K.cords("사다리",[[(s*.19,hy+.44,-2.),(s*.19,hy+.44,.05)] for s in(-1,1)]+[[(-.19,hy+.44,z),(.19,hy+.44,z)] for z in np.arange(-1.9,0,.28)],.016,stl,res=2)
    e,_=grp(lambda:box((0,q,0),(2*q,2*q,.05),stl,bv=.01));e.matrix_basis=T(0,hy+q,.02)@Matrix.Rotation(1.75,4,"X");C.light("AREA",(0,hy,-1.7),34.,(.20,1.,.60),.6,(0,hy,2))
    for i,y in enumerate(np.arange(1.5,46,3.0)):
        on=i not in(2,5,9);box((0,y,3.27),(.22,1.5,.05),lt if on else off,bv=.01)
        if on and y<30: C.light("AREA",(0,y,3.2),42. if i else 20.,(.86,1.,.94),.8,(0,y,0))
    # 통로 한가운데 홀로 선 문
    dr=M("흰문",(.74,.74,.70),.4,coat=.3,var=.10);y=10.6;boxes([((s*.55,y,1.08),(.10,.14,2.16)) for s in(-1,1)]+[((0,y,2.18),(1.20,.14,.10))],M("문틀",(.10,.10,.10),.5));box((0,y,1.05),(1.0,.06,2.08),dr,bv=.012);ball((.38,y-.07,1.02),.035,stl);num("1",(0,y-.05,1.62),R1,s=.72,e=.5);num("2",(0,hy+q+.02,1.16),G2,(PI/2-.18,0,0),.30)
    # 매달린 안내판
    sb=M("안내판",(.03,.13,.09),.5);wt=M("안내흰",(.92,.94,.90),.6,emit=.7,var=0.);box((0,6.4,2.98),(1.7,.05,.38),sb,bv=.01);lab("출구 없음",.24,wt,(0,6.37,2.975));K.cords("줄",[[(s*.7,6.4,3.15),(s*.7,6.4,3.3)] for s in(-1,1)],.006,stl,res=1)
    # 상자 종이에 쓴 글
    cb=M("골판지",(.50,.33,.17),.9,var=.12);ik=M("매직",(.01,.01,.012),.8)
    def f():
        box((0,0,0),(.78,.02,.62),cb,bv=.004)
        for k,t in enumerate(("먹지 말 것","불 꺼지면 숨을 것","문은 하나만")): lab(t,.115,ik,(-.33,-.013,.19-k*.17),align="LEFT",pen=True,ex=0)
    e,_=grp(f);e.matrix_basis=T(-.86,2.75,.42)@Rz(-.42)@Matrix.Rotation(-.16,4,"X");C.light("AREA",(-.3,1.0,2.4),7.,(1.,.95,.85),.4,(-.86,2.7,.4))
    world((.10,.12,.11));cam((.05,-.55,1.62),(0,10.6,1.50),23.5,sh=.0)
def loft(R,m,n=28):
    """(x,y,z,가로 반지름,앞뒤 반지름) 고리를 이어 몸을 만든다"""
    a=np.arange(n)*2*PI/n;V_=[(x+rx*math.cos(q),y+ry*math.sin(q),z) for x,y,z,rx,ry in R for q in a];F=[f for l in range(len(R)-1) for j in range(n) for f in((l*n+j,l*n+(j+1)%n,(l+1)*n+(j+1)%n),(l*n+j,(l+1)*n+(j+1)%n,(l+1)*n+j))];k=len(V_);V_+=[R[0][:3],R[-1][:3]];o=(len(R)-1)*n
    return K.mesh("몸",V_,F+[(k,(j+1)%n,j) for j in range(n)]+[(k+1,o+j,o+(j+1)%n) for j in range(n)],m)
def person(x,y):
    """뒷모습: 모자 달린 웃옷, 청바지, 가방"""
    co=M("웃옷",(.42,.10,.035),.92,var=.12,bump=.3,bscale=70);pt=M("바지",(.030,.045,.085),.95,var=.14,bump=.25,bscale=90);hr=M("머리칼",(.012,.009,.008),.6,var=.1);sk=M("살",(.50,.30,.21),.6);sh=M("신발",(.70,.68,.62),.7);bg=M("가방",(.045,.050,.055),.8,var=.1,bump=.2,bscale=60)
    for s,fy in((-1,.05),(1,-.05)):
        loft([(x+s*.095,y+fy,.05,.050,.055),(x+s*.095,y+fy,.12,.062,.066),(x+s*.092,y+fy*.7,.44,.066,.070),(x+s*.088,y+fy*.4,.66,.082,.086),(x+s*.082,y,.88,.094,.105)],pt);ball((x+s*.10,y+fy+.05,.045),1.,sh,(.052,.125,.045),20)
        loft([(x+s*.262,y+.03,.80,.036,.040),(x+s*.268,y+.015,.90,.046,.050),(x+s*.252,y-.01,1.10,.052,.056),(x+s*.218,y-.005,1.30,.062,.066),(x+s*.170,y,1.41,.060,.066)],co);ball((x+s*.258,y+.035,.755),1.,sk,(.030,.038,.052),16)
    loft([(x,y,.80,.172,.122),(x,y,.86,.186,.134),(x,y,1.02,.176,.126),(x,y,1.20,.190,.130),(x,y,1.33,.196,.122),(x,y,1.41,.155,.105),(x,y,1.46,.080,.078)],co);loft([(x,y+.01,1.42,.052,.055),(x,y+.012,1.53,.050,.055)],sk)
    loft([(x,y-.045,1.36,.110,.050),(x,y-.055,1.42,.125,.070),(x,y-.040,1.475,.098,.070)],co);ball((x,y+.015,1.615),1.,sk,(.074,.090,.110),28);ball((x,y-.006,1.640),1.,hr,(.084,.098,.105),28);[ball((x+s*.080,y+.02,1.605),1.,sk,(.012,.020,.028),12) for s in(-1,1)]
    box((x,y-.17,1.17),(.27,.13,.36),bg,bv=.05);box((x,y-.245,1.09),(.20,.04,.17),bg,bv=.02)
def metro(third=False):
    wl=M("칸벽",(.60,.62,.60),.35,var=.05);fl=M("칸바닥",(.13,.14,.15),.28,var=.12);ce=M("칸천장",(.55,.57,.56),.6);seat=M("의자",(.05,.22,.20),.8,var=.10,bump=.2,bscale=60);stl=M("봉",(.62,.64,.66),.18,1.);lt=M("칸등",(.90,1.,.94),emit=3.4,var=0.);dk=M("고무",(.02,.02,.022),.6);dr=M("칸문",(.48,.50,.51),.28,.8,var=.05)
    W_=1.40;H=2.35;L=44
    box((0,L/2-2,-.04),(2*W_,L,.08),fl,bv=0);box((0,L/2-2,H+.04),(2*W_,L,.08),ce,bv=0)
    A,Bx,Sx,Dx,Gk=[],[],[],[],[];P=5.2;d0=3.4
    for s in(-1,1):
        x=s*W_
        A+=[((x,L/2-2,.42),(.07,L,.84)),((x,L/2-2,2.12),(.07,L,.46))]
        for k in range(-1,8):
            y=d0+k*P;A+=[((x,y+e_*.78,1.3),(.09,.16,2.3)) for e_ in(-1,1)]+[((x,y+P/2,1.35),(.08,.14,1.2))]
            for e_ in(-1,1): Dx+=[((x-s*.012,y+e_*.345,.42),(.05,.68,.84)),((x-s*.012,y+e_*.345,1.87),(.05,.68,.30)),((x-s*.012,y+e_*.63,1.3),(.05,.10,1.)),((x-s*.012,y+e_*.07,1.3),(.05,.12,1.))]
            Gk.append(((x-s*.03,y,1.0),(.03,.014,2.0)))
            if k<7: Sx+=[((s*(W_-.27),y+P/2,.43),(.46,3.5,.12)),((s*(W_-.08),y+P/2,.72),(.10,3.5,.50))]
            Bx+=[]
    boxes(A,wl);boxes(Dx,dr);boxes(Gk,dk);boxes(Sx,seat)
    K.cords("봉",[[(s*.88,d0+k*P+e_*.95,.1),(s*.88,d0+k*P+e_*.95,H)] for s in(-1,1) for k in range(0,7) for e_ in(-1,1)]+[[(s*.62,-2,1.98),(s*.62,L-3,1.98)] for s in(-1,1)],.017,stl,res=3)
    g=np.random.default_rng(2);ys=np.arange(1.2,30,.42);K.cords("끈",[[(s*.62,y,1.97),(s*.62+.02,y+.02,1.80)] for s in(-1,1) for y in ys],.010,dk,res=2)
    for s in(-1,1):
        for y in ys[:34]:
            t=np.linspace(0,2*PI,17);K.cords("고리",[[(s*.62+.055*math.cos(a)+.02,y+.02,1.735+.06*math.sin(a)) for a in t]],.009,wl,res=2)
    boxes([((s*.30,y,H-.01),(.14,1.9,.03)) for s in(-1,1) for i,y in enumerate(np.arange(.5,40,2.2)) if i not in(3,4,8)],lt)
    for i,y in enumerate(np.arange(.5,30,2.2)):
        if i not in(3,4,8): C.light("AREA",(0,y,H-.06),11.,(.84,1.,.93),.8,(0,y,0))
    # 창밖: 구름 위 달밤
    sky=bpy.data.materials.new("밤하늘");sky.use_nodes=True;nn,l=sky.node_tree.nodes,sky.node_tree.links;nn.clear();ge=nn.new("ShaderNodeNewGeometry");sp=nn.new("ShaderNodeSeparateXYZ");l.new(ge.outputs["Position"],sp.inputs[0]);no=nn.new("ShaderNodeTexNoise");no.inputs["Scale"].default_value=.22;no.inputs["Detail"].default_value=9;l.new(ge.outputs["Position"],no.inputs["Vector"]);ad=nn.new("ShaderNodeMath");ad.operation="MULTIPLY_ADD";ad.inputs[1].default_value=9.;l.new(no.outputs[0],ad.inputs[0]);l.new(sp.outputs[2],ad.inputs[2]);mr=nn.new("ShaderNodeMapRange");mr.inputs[1].default_value=-1.;mr.inputs[2].default_value=9.;l.new(ad.outputs[0],mr.inputs[0]);cr=nn.new("ShaderNodeValToRGB");el=cr.color_ramp.elements;el[0].color=(.05,.09,.16,1);el[1].color=(.012,.030,.095,1);q=el.new(.52);q.color=(.62,.72,.90,1);q=el.new(.66);q.color=(.030,.060,.16,1);l.new(mr.outputs[0],cr.inputs[0]);em=nn.new("ShaderNodeEmission");em.inputs[1].default_value=1.25;l.new(cr.outputs[0],em.inputs[0]);o=nn.new("ShaderNodeOutputMaterial");l.new(em.outputs[0],o.inputs[0])
    for s in(-1,1): K.mesh("하늘",[(s*13,-6,-9),(s*13,90,-9),(s*13,90,22),(s*13,-6,22)],[(0,1,2,3)],sky,smooth=False)
    mo=M("달",(1.,.95,.80),emit=3.2,var=.10);ball((12,33.,5.2),2.1,mo,seg=48);C.light("AREA",(6,8,4),160.,(.45,.62,1.),3.,(0,8,.5));C.light("AREA",(-6,8,4),90.,(.45,.62,1.),3.,(0,8,.5))
    # 안내 화면과 문 번호
    box((0,4.9,2.14),(1.16,.06,.27),dk,bv=.01);led=M("전광판",(1.,.28,.03),emit=4.,var=0.);lab("이번 역은 없습니다",.130,led,(0,4.865,2.135))
    [box((s*1.13,d0-.80,1.97),(.34,.05,.36),dk,bv=.02) for s in(-1,1)];num("1",(-1.13,d0-.835,1.965),R1,s=.30);num("2",(1.13,d0-.835,1.965),G2,s=.30)
    # 바닥에 쓴 글
    ik=M("바닥글",(.85,.84,.76),.9,emit=.7,var=.10)
    for k,t in enumerate(("앉지 마","창밖을 보면 안 돼","내릴 문은")): lab(t,.33,ik,(-.80,3.10-k*.50,.004),(0,0,0),"LEFT",True,0)
    if third: person(.10,3.95);C.light("AREA",(.5,2.4,2.2),10.,(.84,1.,.93),.5,(.1,3.95,1.2))
    world((.07,.085,.10));cam((.0,-.95,1.60),(0,10,1.08),22.5,sh=.0)
if __name__=="__main__":
    k,out,w,spp,th=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);C.reset();r=bpy.context.scene.render;r.threads_mode="FIXED";r.threads=th;dict(third=lambda:metro(True),school=school,mart=mart,metro=metro)[k]();C.render(out,(w,w*16//9),spp)
