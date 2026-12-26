"""첫 장면: 덩크 -> 유리가 하얗게 갈라지고 쏟아진다. python shatter.py 나갈폴더 장,장|a-b [표본] [크기%]"""
import sys;OUTD,FR=sys.argv[1:3];SPP=int(sys.argv[3]) if len(sys.argv)>3 else 16;PC=int(sys.argv[4]) if len(sys.argv)>4 else 75
sys.argv=["hoop.py","lib","x","1080","1920"];VAR=__import__('os').environ.get('SH','0')
exec(open("hoop.py").read())
print('판',VAR,flush=True)
if VAR=='1': PAD.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.17,.022,.028,1)
import numpy as np,random;from scipy.spatial import Voronoi
FPS=24;TB=.50        # 유리가 깨지는 때(초)
rng=np.random.default_rng(12);ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
gw,gh=1.80,1.03;C0=np.array([0,RZ-.02-BB-.02])   # 유리 왼아래가 (-gw/2,0)
def clip(poly):       # 네모 안으로 자르기
    for ax,lim,sg in((0,-gw/2,1),(0,gw/2,-1),(1,0,1),(1,gh,-1)):
        o=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            a,b=sg*(p[ax]-lim),sg*(q[ax]-lim)
            if a>=0:o.append(p)
            if a*b<0:o.append(p+(q-p)*(a/(a-b)))
        poly=o
        if len(poly)<3:return []
    return poly
pts=[]
while len(pts)<3200:  # 림 자리 둘레는 잘게
    p=np.array([rng.uniform(-gw/2,gw/2),rng.uniform(0,gh)]);d=np.linalg.norm(p-C0)
    if rng.random()<.25+.75*np.exp(-d/.35): pts.append(p)
pts=np.array(pts);far=np.array([[-9,-9],[9,-9],[-9,9],[9,9],[0,-9],[0,9],[-9,0],[9,0.]]);vo=Voronoi(np.vstack([pts,far]));TH=.012
co_,fa,sid,cen=[],[],[],[]
for i in range(len(pts)):
    r=vo.regions[vo.point_region[i]]
    if -1 in r or not r: continue
    P=clip([vo.vertices[k] for k in r])
    if len(P)<3: continue
    P=np.array(P);A=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);P=P if A>0 else P[::-1];c=P.mean(0);n=len(P);b=len(co_);k=len(cen);cen.append(c)
    for y in(-TH/2,TH/2): co_+=[(p[0],y,p[1]) for p in P]
    fa.append([b+j for j in range(n)]);fa.append([b+n+j for j in range(n)][::-1]);fa+=[[b+j,b+n+j,b+n+(j+1)%n,b+(j+1)%n] for j in range(n)];sid+=[k]*(2*n)
co_=np.array(co_);sid=np.array(sid);cen=np.array(cen);N=len(cen);rel=co_-np.c_[cen[sid,0],np.zeros(len(sid)),cen[sid,1]]
me=bpy.data.meshes.new("gl");me.from_pydata(co_.tolist(),[],fa);go_=bpy.data.objects.new("gl",me);sc.collection.objects.link(go_);go_.location=(0,BY+.015,BB+.02)
at=me.attributes.new("cr","FLOAT","POINT");dist=np.linalg.norm(cen-C0,axis=1)
def gmat():           # 성한 유리(맑음) <-> 금 간 유리(하얗게 반짝임)
    x=bpy.data.materials.new("glass");x.use_nodes=True;t=x.node_tree;t.nodes.clear();N_=t.nodes.new;L=t.links.new
    o=N_("ShaderNodeOutputMaterial");tr=N_("ShaderNodeBsdfTransparent");tr.inputs[0].default_value=(.90,.96,.95,1);gs=N_("ShaderNodeBsdfGlossy");gs.inputs["Roughness"].default_value=.06;fr=N_("ShaderNodeFresnel");fr.inputs[0].default_value=1.5;m1=N_("ShaderNodeMixShader");L(fr.outputs[0],m1.inputs[0]);L(tr.outputs[0],m1.inputs[1]);L(gs.outputs[0],m1.inputs[2])
    # 잔금: 촘촘한 세포 모양의 하얀 줄
    ge=N_("ShaderNodeAttribute");ge.attribute_name="uvw";vv=N_("ShaderNodeTexVoronoi");vv.feature="DISTANCE_TO_EDGE";vv.inputs["Scale"].default_value=62;L(ge.outputs["Vector"],vv.inputs["Vector"]);rp=N_("ShaderNodeValToRGB");rp.color_ramp.elements[0].color=(1,1,1,1);rp.color_ramp.elements[1].color=(.10,.10,.10,1);rp.color_ramp.elements[1].position=.16;L(vv.outputs["Distance"],rp.inputs[0])
    df=N_("ShaderNodeBsdfDiffuse");df.inputs[0].default_value=(.86,.94,.95,1);tl=N_("ShaderNodeBsdfTranslucent");tl.inputs[0].default_value=(.86,.95,.96,1);m2=N_("ShaderNodeMixShader");m2.inputs[0].default_value=.6;L(df.outputs[0],m2.inputs[1]);L(tl.outputs[0],m2.inputs[2])
    a=N_("ShaderNodeAttribute");a.attribute_name="cr";mu=N_("ShaderNodeMath");mu.operation="MULTIPLY";L(a.outputs["Fac"],mu.inputs[0]);L(rp.outputs[0],mu.inputs[1]);m3=N_("ShaderNodeMixShader");L(mu.outputs[0],m3.inputs[0]);L(m1.outputs[0],m3.inputs[1]);L(m2.outputs[0],m3.inputs[2]);L(m3.outputs[0],o.inputs[0]);return x
me.materials.append(gmat());uv=me.attributes.new("uvw","FLOAT_VECTOR","POINT");uv.data.foreach_set("vector",co_.astype("f4").ravel())
# 움직임: 림 가까이부터 떨어진다. 조금 느린 화면(슬로)
SL=.245;ang=np.arctan2(cen[:,1]-C0[1],cen[:,0]-C0[0]);cl=(np.floor(ang*4+rng.uniform(0,.5,N))*7+np.floor(dist*6)).astype(int);r2=np.random.default_rng(5);cj=dict((k,r2.normal(0,1,4)) for k in set(cl.tolist()));J=np.array([cj[k] for k in cl.tolist()])
t0=.16+dist*.50+.10*np.abs(J[:,0])+.05*rng.random(N);t0+=.38*(cen[:,1]/gh)**2;stay=((cen[:,1]>gh-.10)|(np.abs(cen[:,0])>gw/2-.07))&(rng.random(N)<.55);t0[stay]+=rng.uniform(.5,1.6,stay.sum())
pw=np.exp(-dist/.5);v0=np.c_[(cen[:,0])*.55+.18*J[:,1]+rng.normal(0,.16,N),-(.35+1.5*pw)*(.55+.45*rng.random(N))-.25*J[:,2]*.6,.35*pw*rng.normal(0,1,N)+.10*J[:,3]]
v0[rng.random(N)<.22,1]*=-.7;ax=rng.normal(0,1,(N,3));ax/=np.linalg.norm(ax,axis=1)[:,None];wv=rng.normal(0,5.5,N)
def rot(t):           # 조각마다 돌리기(로드리게스)
    a=wv*t;c,s=np.cos(a)[:,None],np.sin(a)[:,None];u=ax;R=np.zeros((N,3,3));x,y,z=u.T
    K=np.zeros((N,3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-z,y,z,-x,-y,x
    return np.eye(3)[None]+s[...,None]*K+(1-c)[...,None]*(K@K)
def glass_at(t):
    q=t-TB;cr=np.clip((q-dist*.19)/.045,0,1) if q>0 else np.zeros(N);T=np.clip(q-t0,0,None)*SL*1.75;p=np.c_[cen[:,0],np.zeros(N),cen[:,1]]+v0*T[:,None];p[:,2]-=4.9*T**2;sh=1-.10*np.clip(T*2,0,1)
    w=np.einsum("nij,nj->ni",rot(T)[sid],rel)*sh[sid,None]+p[sid]
    if q>0: w[:,1]+=-.012*np.exp(-dist[sid]/.3)*min(1,q/.04)*(T[sid]==0)
    me.vertices.foreach_set("co",w.astype("f4").ravel());at.data.foreach_set("value",cr[sid].astype("f4"));me.update()
frame()
def plate():          # 깨지기 전 한 장짜리 유리와 흰 네모
    p=box((0,BY+.015,BB+.02+gh/2),(gw,TH,gh),mat("p",(1,1,1)));p.data.materials.clear();x=me.materials[0].copy();x.name="clear";t=x.node_tree;o=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"][0];m1=[n for n in t.nodes if n.type=="MIX_SHADER" and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=="FRESNEL"][0];t.links.new(m1.outputs[0],o.inputs[0]);p.data.materials.append(x);w=mat("line",(.9,.9,.88),.6);z0=RZ+.02
    return p,[box((s*.29,BY+.005,z0+.225),(.05,.004,.50),w) for s in(-1,1)]+[box((0,BY+.005,z0+z),(.53,.004,.05),w) for z in(0.,.45)]
PL,LN=plate()
pre=set(bpy.data.objects);rim();RIM=[o for o in bpy.data.objects if o not in pre]
BALL=bpy.data.objects.new("b",None);sc.collection.objects.link(BALL);_l=mat("orange",(.62,.17,.035),.6);_k=mat("seam",(.02,.015,.012),.7);ball((0,0,0),.120,_l).parent=BALL
for _r in((0,0,0),(math.pi/2,0,0),(0,math.pi/2,0)): bpy.ops.mesh.primitive_torus_add(location=(0,0,0),major_radius=.1195,minor_radius=.0028,major_segments=64);_o=bpy.context.object;_o.rotation_euler=_r;_o.data.materials.append(_k);_o.parent=BALL
from mathutils import Quaternion
G0=V((0,-.13,RZ));DC=3.05
root=bpy.data.objects.new("r",None);sc.collection.objects.link(root);root.location=(0,BY,RZ)
if VAR in '28': root.location=(0,BY-.035,RZ);RIM=[o for i,o in enumerate(RIM) if i!=1];box((0,BY-.022,RZ-.075),(.17,.03,.05),STL,.004);box((0,BY-.055,RZ-.085),(.10,.06,.05),mat('sp',(.8,.55,.05),.3,.6),.01)
for o in RIM: o.location-=root.location;o.parent=root
if VAR=='4':
    stay=stay|((cen[:,1]>gh-.16)&(rng.random(N)<.7));t0[stay]=99;[setattr(o,'hide_render',True) for o in RIM]
    x=bpy.data.materials.new('tape');x.use_nodes=True;t_=x.node_tree;b_=t_.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=.4;tc=t_.nodes.new('ShaderNodeTexCoord');sx=t_.nodes.new('ShaderNodeSeparateXYZ');t_.links.new(tc.outputs['Object'],sx.inputs[0]);a_=t_.nodes.new('ShaderNodeMath');a_.operation='ADD';t_.links.new(sx.outputs[0],a_.inputs[0]);t_.links.new(sx.outputs[2],a_.inputs[1]);m_=t_.nodes.new('ShaderNodeMath');m_.operation='MODULO';m_.inputs[1].default_value=.26;ad_=t_.nodes.new('ShaderNodeMath');ad_.operation='ADD';ad_.inputs[1].default_value=13;t_.links.new(a_.outputs[0],ad_.inputs[0]);t_.links.new(ad_.outputs[0],m_.inputs[0]);g_=t_.nodes.new('ShaderNodeMath');g_.operation='GREATER_THAN';g_.inputs[1].default_value=.13;t_.links.new(m_.outputs[0],g_.inputs[0]);mm=t_.nodes.new('ShaderNodeMix');mm.data_type='RGBA';mm.inputs[6].default_value=(.95,.62,.02,1);mm.inputs[7].default_value=(.012,.012,.014,1);t_.links.new(g_.outputs[0],mm.inputs[0]);t_.links.new(mm.outputs[2],b_.inputs['Base Color'])
    TAPE=[]
    for z_,a1,y_,s_ in((.80,-.20,-.05,1),(.30,.16,-.07,-1),(.55,-.05,-.09,1)):
        P_=[];n_=60
        for i in range(n_+1): u=i/n_*2.5-1.25;w=.014*math.sin(u*7+z_*9);P_+=[(u,w,-.055-.03*(1-(u/1.25)**2)),(u,w+.012*math.sin(u*11),.055-.03*(1-(u/1.25)**2))]
        me_=bpy.data.meshes.new('t');me_.from_pydata(P_,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n_)]);o_=bpy.data.objects.new('t',me_);me_.materials.append(x);sc.collection.objects.link(o_);o_.rotation_euler=(0,a1,0);TAPE.append((o_,z_,a1,y_,s_))
def card():          # 선수 그림: 카메라와 나란한 판
    import json;D=3.05;im=bpy.data.images.load(os.path.abspath("g/man_cut.png"));w_,h_=im.size
    x=bpy.data.materials.new("man");x.use_nodes=True;t=x.node_tree;t.nodes.clear();N_=t.nodes.new;L=t.links.new;i=N_("ShaderNodeTexImage");i.image=im;e=N_("ShaderNodeEmission");tr=N_("ShaderNodeBsdfTransparent");m=N_("ShaderNodeMixShader");o=N_("ShaderNodeOutputMaterial");L(i.outputs[0],e.inputs[0]);L(i.outputs[1],m.inputs[0]);L(tr.outputs[0],m.inputs[1]);L(e.outputs[0],m.inputs[2]);L(m.outputs[0],o.inputs[0])
    f=(co.matrix_world.to_quaternion()@V((0,0,-1)));top=CAM+f*D;hh=2*D*18/30;ww=hh*w_/h_
    bpy.ops.mesh.primitive_plane_add(size=1);p=bpy.context.object;p.data.materials.append(x);p.scale=(ww,hh,1);p.rotation_euler=co.rotation_euler;p.location=top;p.visible_shadow=False;return p,top,f
co0=co.matrix_world.copy();bpy.context.view_layer.update();HAS=VAR!='4' and os.path.exists("g/man_cut.png")
if HAS: MAN,M0,FW=card();S0=tuple(MAN.scale)
up=co.matrix_world.to_quaternion()@V((0,1,0));rt=co.matrix_world.to_quaternion()@V((1,0,0));cr0=co.rotation_euler.copy();cr1=cr0.copy()
if VAR=="1": co.data.lens=58;_t=V((.05,.05,3.03));cr1=(_t-CAM).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
if VAR=='4': co.data.lens=42
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.25
sc.cycles.samples=SPP;sc.render.resolution_percentage=PC;sc.cycles.transparent_max_bounces=24;sc.cycles.max_bounces=5;sc.render.use_persistent_data=True
def setup(n):
    t=n/FPS
    if VAR=='8': PV.rotation_euler=(.018*ss(t,.45,.55)+.20*max(0,t-.72)**1.7,0,0)
    q=t-TB if VAR in '01' else (-1 if VAR in '28' else 9.);glass_at(t+(8 if VAR=='4' else 0));PL.hide_render=q>0;go_.hide_render=q<=0;[setattr(o,'hide_render',q>.10) for o in LN]
    # 선수: 림 위에서 공을 내리꽂고(0.40초) 매달렸다가, 뜯긴 림을 쥔 채 내려간다
    r=.25*(1-ss(t,-.10,.39));pull=.05*ss(t,.40,.54);fall=max(0,q-.10)*SL*1.75;dz=4.9*fall**2*.80;sw=.07*math.sin(max(0,t-.40)*2.6)*ss(t,.40,.9)
    
    if VAR in '28':
        TR=3.0 if VAR=='2' else .98;q=0;th=.40*ss(t,.38,.60)+.05*math.exp(-max(0,t-.6)*5)*math.sin(max(0,t-.6)*16)+.018*math.sin(max(0,t-.8)*5) if t<TR else .40*math.exp(-(t-TR)*4.2)*math.cos((t-TR)*21);sw=.06*math.sin(max(0,t-.40)*2.6)*ss(t,.40,.9)*(1 if t<TR else 1);d_=max(0,t-TR)
        root.rotation_euler=(max(-.10,th),0,0);bpy.context.view_layer.update();m_=root.matrix_world.copy()
        if d_>0: root.rotation_euler=(.40,0,0);bpy.context.view_layer.update();m_=root.matrix_world.copy();root.rotation_euler=(max(-.10,th),0,0)
        g=m_@V((0,-root.location.y-.13,0));g.z+=r-4.9*d_**2
    else: root.rotation_euler=(.16*ss(t,.40,.54)+min(.18,.5*fall),0,0);root.location=(0,BY-.02*ss(q,0,.05)-.25*fall,RZ-dz);bpy.context.view_layer.update();g=root.matrix_world@V((0,-BY-.13,0));g.z+=r
    if HAS:
        dp=lambda p:(p-CAM).dot(FW_);at0=CAM+(G0-CAM)*(DC/dp(G0));D1=min(DC,dp(g)-.47);at1=CAM+(g-CAM)*(D1/dp(g));k_=(D1/dp(g))/(DC/dp(G0))*dp(G0)/dp(g)*dp(g)/dp(G0);R_=Quaternion(FW_,sw);MAN.location=at1+R_@((M0-at0)*k_);MAN.rotation_euler=(R_@cr0.to_quaternion()).to_euler();MAN.scale=(S0[0]*k_,S0[1]*k_,1)
    [setattr(o,'hide_render',t>1.) for o in BALL.children]
    tb=max(0,t-.40);T_=tb*.55;BALL.location=(0,-.03+.40*ss(T_,.05,.22),RZ+.02+.34*(1-ss(t,-.10,.39)) if t<.40 else RZ+.02-1.1*T_-4.9*T_**2);BALL.rotation_euler=(2.5*t,.3,.2)
    k=math.exp(-max(0,q)*7)*(q>0);co.location=CAM+FW_*(.22*ss(t,0,3.2))+rt*.018*k*math.sin(q*70)+up*.022*k*math.cos(q*83);co.rotation_euler=cr1
    if VAR=='2': co.data.lens=30+13*ss(t,.2,2.8)
    if VAR=='4':
        BALL.location=(0,0,-9);co.location=CAM+FW_*.12*t+rt*.10*t;co.rotation_euler=(V((.0,.1,3.33))-co.location).to_track_quat('-Z','Y').to_euler()
        for i,(o_,z_,a1,y_,s_) in enumerate(TAPE): u=ss(t,.12+.24*i,.42+.24*i);e_=math.exp(-max(0,t-.42-.24*i)*9)*(t>.42+.24*i);o_.location=(s_*(1-u)*3.6,BY+y_,BB+z_+.03*e_*math.sin(t*60));o_.hide_render=u<=0
if VAR=='8':      # 골대 전체가 앞으로 기운다
    PV=bpy.data.objects.new('pv',None);sc.collection.objects.link(PV);PV.location=(0,3.6,BB+.40);bpy.context.view_layer.update();im_=PV.matrix_world.inverted()
    for o in list(bpy.data.objects):
        if o.type in('CAMERA','LIGHT') or o.parent or o in(PV,BALL) or (HAS and o==MAN) or o.location.y>3.: continue
        o.parent=PV;o.matrix_parent_inverse=im_
FW_=co.matrix_world.to_quaternion()@V((0,0,-1))
os.makedirs(OUTD,exist_ok=True)
L_=[int(x) for x in FR.split(",")] if "," in FR or "-" not in FR else list(range(*[int(x) for x in FR.split("-")]))
for n in L_:
    f=os.path.abspath(f"{OUTD}/{n:04d}.png")
    if os.path.exists(f): continue
    setup(n);sc.render.filepath=f;bpy.ops.render.render(write_still=True);print("장",n,flush=True)
