"""요즘 빠른 리프트 승강장(입체). python lift3.py 나갈폴더 장번호들|시작-끝 [표본] [크기%]
A 0~: 집게가 밧줄을 놓음 / B: 천천히 사람을 태움 / C: 다시 묾 / D: 산으로 올라감"""
import bpy,math,sys,os,random,numpy as np;from mathutils import Vector as V
out,fr=sys.argv[1:3];SPP=int(sys.argv[3]) if len(sys.argv)>3 else 16;PC=int(sys.argv[4]) if len(sys.argv)>4 else 100;os.makedirs(out,exist_ok=True)
FR=[f for p in fr.split(",") for f in(range(int(p.split("-")[0]),int(p.split("-")[1])+1) if "-" in p else [int(p)])]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;FPS=24;pi=math.pi;OD="/tmp/claude-0/s/884718978746/scratchpad/sk/o/"
cl=lambda x:min(1,max(0,x));mx=lambda a,b,k:a+(b-a)*k
def ss(x,a=0,b=1): q=cl((x-a)/(b-a));return q*q*(3-2*q)
def mat(n,c,r=.5,m=0,coat=0,noise=0,scale=14,bump=0,e=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];I=b.inputs;I["Base Color"].default_value=(*c,1);I["Roughness"].default_value=r;I["Metallic"].default_value=m;I["Coat Weight"].default_value=coat
    if e: I["Emission Color"].default_value=(*c,1);I["Emission Strength"].default_value=e
    if noise or bump:
        co=t.nodes.new("ShaderNodeTexCoord");n_=t.nodes.new("ShaderNodeTexNoise");n_.inputs["Scale"].default_value=scale;n_.inputs["Detail"].default_value=7;t.links.new(co.outputs["Object"],n_.inputs["Vector"])
        if noise: r_=t.nodes.new("ShaderNodeValToRGB");e0,e1=r_.color_ramp.elements;e0.position=.3;e1.position=.7;e0.color=(*[v*(1-noise) for v in c],1);e1.color=(*[min(1,v*(1+noise)) for v in c],1);t.links.new(n_.outputs["Fac"],r_.inputs["Fac"]);t.links.new(r_.outputs["Color"],I["Base Color"])
        if bump: u=t.nodes.new("ShaderNodeBump");u.inputs["Strength"].default_value=bump;u.inputs["Distance"].default_value=.02;t.links.new(n_.outputs["Fac"],u.inputs["Height"]);t.links.new(u.outputs["Normal"],I["Normal"])
    return x
GAL=mat("gal",(.52,.55,.58),.36,.9,noise=.18,scale=9,bump=.04);STL=mat("stl",(.60,.61,.62),.24,1,noise=.1,scale=30);DRK=mat("drk",(.035,.038,.042),.45,.5,noise=.3,scale=20);ORG=mat("org",(1.,.20,.012),.32,0,coat=.5,noise=.08,scale=30);RUB=mat("rub",(.018,.018,.02),.75,noise=.4,scale=40,bump=.3);BLU=mat("blu",(.02,.09,.24),.35,.2,coat=.4);WHT=mat("wht",(.78,.80,.82),.4,noise=.05);PAD=mat("pad",(.03,.032,.036),.55,noise=.3,scale=60,bump=.15);SPR=mat("spr",(.95,.62,.05),.3,.2,coat=.4)
JKT=mat("jkt",(.78,.055,.03),.62,noise=.10,scale=7,bump=.10);JK2=mat("jk2",(.05,.055,.065),.62,noise=.2,scale=9,bump=.1);PNT=mat("pnt",(.045,.075,.13),.70,noise=.2,scale=8,bump=.12);GLV=mat("glv",(.03,.03,.033),.7,noise=.3,scale=20,bump=.2);HEL=mat("hel",(.82,.84,.86),.25,coat=.6);GOG=mat("gog",(1.,.30,.02),.10,.35,coat=1);BUF=mat("buf",(.05,.16,.32),.85,noise=.25,scale=30,bump=.2);BTS=mat("bts",(.75,.76,.78),.35,coat=.3);SKI=mat("ski",(.03,.30,.55),.25,coat=.6)
def ob(m,par=None,sm=True):
    o=bpy.context.object;o.data.materials.clear();o.data.materials.append(m)
    if par: o.parent=par
    if sm: [setattr(f,"use_smooth",True) for f in o.data.polygons]
    return o
def box(c,s,m,par=None,bv=.012,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=ob(m,par,False);o.scale=s
    if rot: o.rotation_euler=rot
    if bv:
        me=o.data
        for v in me.vertices: v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
        o.scale=(1,1,1);b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=3;[setattr(f,"use_smooth",True) for f in me.polygons];o.modifiers.new("w","WEIGHTED_NORMAL")
    return o
def rod(p,q,r,m,par=None,v=32,r2=None):
    p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p+q)/2);o=ob(m,par,False);o.rotation_euler=d.to_track_quat("Z","Y").to_euler();[setattr(f,"use_smooth",len(f.vertices)==4) for f in o.data.polygons]
    b=o.modifiers.new("b","BEVEL");b.width=min(.006,r*.25);b.segments=2;b.limit_method="ANGLE";return o
def tube(ps,r,m,par=None,cyc=False,bend=.12):   # 모서리를 둥글린 쇠관
    ps=[V(p) for p in ps];q=[]
    for i,p in enumerate(ps):
        if not cyc and i in(0,len(ps)-1): q.append(p);continue
        a,b=ps[i-1],ps[(i+1)%len(ps)];u=(a-p);w=(b-p);k=min(bend,u.length*.49,w.length*.49);u=p+u.normalized()*k;w=p+w.normalized()*k
        for j in range(7): t=j/6;q.append(u*(1-t)**2+p*2*t*(1-t)+w*t*t)
    c=bpy.data.curves.new("t","CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new("POLY");s.points.add(len(q)-1);s.use_cyclic_u=cyc
    for a,b in zip(s.points,q): a.co=(*b,1)
    o=bpy.data.objects.new("t",c);c.materials.append(m);sc.collection.objects.link(o);o.parent=par;s.use_smooth=True;return o
def emp(c=(0,0,0),par=None): o=bpy.data.objects.new("e",None);o.location=c;o.parent=par;sc.collection.objects.link(o);return o
H=3.35;DROP=.17;LAY=.60;VR=3.0
# ---------- 집게와 의자 ----------
def carrier(chair=True):
    g=emp();u=dict(g=g)
    box((0,.10,.26),(.46,.17,.13),GAL,g,.02);box((0,.0,.36),(.62,.13,.035),DRK,g,.01)         # 몸통, 위의 미끄럼판
    for s in(-1,1):      # 굴러가는 바퀴
        rod((s*.17,.19,.25),(s*.17,.24,.25),.085,RUB,g,48);rod((s*.17,.185,.25),(s*.17,.246,.25),.05,ORG,g);rod((s*.17,.12,.25),(s*.17,.26,.25),.018,STL,g)
    # 고정 턱(뒤쪽)과 움직이는 턱(앞쪽). 끝에서 본 모양을 앞뒤로 늘인다
    def jaw(sg,m,par):
        n=9;R=.040;pr=[(sg*(R*math.cos(a)),R*math.sin(a)) for a in np.linspace(.55*pi,-.42*pi,n)];ou=[(sg*((R+.042)*math.cos(a)),(R+.042)*math.sin(a)) for a in np.linspace(-.42*pi,.22*pi,n)]
        P=pr+ou+[(sg*.085,.20),(sg*.012,.20)];N=len(P);L=.17;vs=[(-L,y,z) for y,z in P]+[(L,y,z) for y,z in P];f=[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
        me=bpy.data.meshes.new("j");me.from_pydata(vs,[],f);me.update();o=bpy.data.objects.new("j",me);me.materials.append(m);sc.collection.objects.link(o);o.parent=par
        import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
        md=o.modifiers.new("b","BEVEL");md.width=.008;md.segments=3;md.limit_method="ANGLE";[setattr(q,"use_smooth",True) for q in me.polygons];o.modifiers.new("w","WEIGHTED_NORMAL");return o
    jaw(1,STL,g);pv=emp((0,-.05,.20),g);u["jaw"]=pv;j=jaw(-1,ORG,pv);j.location=(0,.05,-.20)
    rod((-.20,-.05,.20),(.20,-.05,.20),.022,STL,g)
    # 누름 팔: 앞쪽으로 뻗고 끝에 굴림쇠. 용수철을 누른다
    lv=emp((0,-.05,.20),g);u["lev"]=lv;box((.0,-.16,.05),(.085,.26,.04),ORG,lv,.012);rod((-.03,-.30,.055),(.03,-.30,.055),.045,RUB,lv,40);rod((-.036,-.30,.055),(.036,-.30,.055),.022,STL,lv)
    u["spr"]=[]
    for s in(-1,1):
        n=140;T=7;c=bpy.data.curves.new("s","CURVE");c.dimensions="3D";c.bevel_depth=.0085;c.bevel_resolution=4;sp=c.splines.new("POLY");sp.points.add(n-1)
        o=bpy.data.objects.new("s",c);c.materials.append(SPR);sc.collection.objects.link(o);o.parent=g;o.location=(s*.115,-.155,.10);u["spr"].append(o);rod((s*.115,-.155,.085),(s*.115,-.155,.10),.05,DRK,g)
    box((0,-.115,.085),(.33,.16,.02),DRK,g,.006)
    if chair:
        h=emp((-.30,0,0),g);u["ch"]=h
        rod((-.0,.10,.26),(.12,.10,.26),.045,STL,h);tube([(-.03,.10,.26),(-.03,-.40,.20),(-.03,-.40,-.55),(-.03,0,-1.0),(-.03,0,-1.42)],.034,GAL,h,bend=.22)
        Z=-H;W=.74;tube([(-.03,-.0,Z+1.93),(-.03,-W,Z+1.93),(-.03,-W,Z+.50),(.48,-W,Z+.46)],.024,GAL,h,bend=.16);tube([(-.03,.0,Z+1.93),(-.03,W,Z+1.93),(-.03,W,Z+.50),(.48,W,Z+.46)],.024,GAL,h,bend=.16)
        for k in(-1,1):
            box((.24,k*.35,Z+.50),(.50,.66,.085),PAD,h,.035);box((.005,k*.35,Z+.83),(.075,.66,.50),PAD,h,.032,rot=(0,-.14,0));box((-.045,k*.35,Z+.83),(.02,.60,.44),BLU,h,.008,rot=(0,-.14,0))
        rod((.10,-W,Z+.45),(.10,W,Z+.45),.02,GAL,h);rod((.40,-W,Z+.45),(.40,W,Z+.45),.02,GAL,h);tube([(-.05,-W,Z+1.35),(-.35,-W,Z+1.75),(-.35,W,Z+1.75),(-.05,W,Z+1.35)],.018,ORG,h,bend=.1)   # 올려 둔 안전 막대
    return u
def setc(u,x,op,z=0.,sw=0.,pit=0.):
    u["g"].location=(x,0,H+z);u["g"].rotation_euler=(0,-pit,0);u["jaw"].rotation_euler=(-.62*op,0,0);u["lev"].rotation_euler=(.42*op-.0+.10*(1-op)*-1,0,0)
    for s in u["spr"]:
        P=s.data.splines[0].points;n=len(P);h=mx(.135,.070,op)
        for i,p in enumerate(P): a=i/(n-1);p.co=(.034*math.cos(a*7*2*pi),.034*math.sin(a*7*2*pi),a*h,1)
    if "ch" in u: u["ch"].rotation_euler=(0,sw+pit,0)
# ---------- 밧줄 ----------
RM=bpy.data.materials.new("rope");RM.use_nodes=True;_t=RM.node_tree;_b=_t.nodes["Principled BSDF"];_a=_t.nodes.new("ShaderNodeVertexColor");_a.layer_name="c";_t.links.new(_a.outputs[0],_b.inputs["Base Color"]);_b.inputs["Metallic"].default_value=.65;_b.inputs["Roughness"].default_value=.38
RO=None
def rope(path,x0,x1,ph,rel,name="rope",R=.036):
    """path(x)->z. ph: 밧줄이 간 거리, rel: 화면에서 흐르는 빠르기(크면 꼬임이 흐려짐)"""
    old=bpy.data.objects.get(name)
    if old: m=old.data;bpy.data.objects.remove(old);bpy.data.meshes.remove(m)
    dx=.02 if x1-x0<9 else .05;xs=np.arange(x0,x1,dx);na=36;th=np.linspace(0,2*pi,na,endpoint=False);k=1-.80*cl(rel);tw=2*pi*(xs-ph)/LAY
    zc=np.array([path(x) for x in xs]);X=np.repeat(xs[:,None],na,1);r=R*(1-.17*k*(1-np.abs(np.cos(3*(th[None]-tw[:,None])))));vv=np.stack([X,r*np.cos(th)[None].repeat(len(xs),0) if 0 else r*np.cos(th),zc[:,None]+r*np.sin(th)],-1).reshape(-1,3)
    n=len(xs);i=np.arange(n-1)[:,None]*na;j=np.arange(na)[None];j2=(j+1)%na;F=np.stack([i+j,i+j2,i+na+j2,i+na+j],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name);me.from_pydata(vv.tolist(),[],F.tolist());me.update();d=((xs-ph)+.45)%.9-.45;w=.05+.10*cl(rel);q=np.clip(1.6-np.abs(d)/w,0,1);c=me.color_attributes.new("c","FLOAT_COLOR","POINT");base=np.array([.30,.31,.32]);mk=np.array([1.,.55,.02]);col=base[None]*(1-q[:,None])+mk[None]*q[:,None];groove=(1-.55*k*(1-np.abs(np.cos(3*(th[None]-tw[:,None])))))
    C=np.ones((n*na,4),"f4");C[:,:3]=(col[:,None]*groove[...,None]).reshape(-1,3);c.data.foreach_set("color",C.ravel());me.polygons.foreach_set("use_smooth",np.ones(len(F),bool));o=bpy.data.objects.new(name,me);me.materials.append(RM);sc.collection.objects.link(o);return o
# ---------- 사람 (얼굴은 고글과 목도리로 가림) ----------
def cap(p,q,r,r2=None):
    p,q=V(p),V(q);r2=r if r2 is None else r2;return [(p.lerp(q,i/11),mx(r,r2,i/11)) for i in range(12)]
_ic=None
def blob(balls,m,vox,par,name,dis=0,sm=6):
    """공을 이어 붙인 뒤 매끈하게 다듬어 옷 모양을 만든다"""
    global _ic
    if _ic is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);o=bpy.context.object;_ic=(np.array([v.co[:] for v in o.data.vertices]),np.array([f.vertices[:] for f in o.data.polygons]));bpy.data.objects.remove(o)
    a,f=_ic;vs=np.concatenate([a*r+np.array(p[:]) for p,r in balls]);fs=np.concatenate([f+i*len(a) for i in range(len(balls))]);me=bpy.data.meshes.new(name);me.from_pydata(vs.tolist(),[],fs.tolist());me.update();o=bpy.data.objects.new(name,me);me.materials.append(m);sc.collection.objects.link(o);o.parent=par
    r=o.modifiers.new("r","REMESH");r.mode="VOXEL";r.voxel_size=vox;r.use_smooth_shade=True;s=o.modifiers.new("s","SMOOTH");s.factor=.6;s.iterations=sm
    if dis:
        t=bpy.data.textures.get("wr") or bpy.data.textures.new("wr","CLOUDS");t.noise_scale=.075;t.noise_depth=2;d=o.modifiers.new("d","DISPLACE");d.texture=t;d.strength=dis;d.mid_level=.5
    return o
def two(x,name,lo,hi):      # 위쪽은 어두운 천, 사이에 밝은 띠
    t=x.node_tree;b=t.nodes["Principled BSDF"];co=t.nodes.new("ShaderNodeTexCoord");sp=t.nodes.new("ShaderNodeSeparateXYZ");t.links.new(co.outputs["Object"],sp.inputs[0]);v=t.nodes.new("ShaderNodeValue");v.name="YK";d=t.nodes.new("ShaderNodeMath");d.operation="SUBTRACT";t.links.new(sp.outputs[2],d.inputs[0]);t.links.new(v.outputs[0],d.inputs[1])
    m=t.nodes.new("ShaderNodeMapRange");m.inputs[1].default_value=-.2;m.inputs[2].default_value=.2;t.links.new(d.outputs[0],m.inputs[0]);r=t.nodes.new("ShaderNodeValToRGB");r.color_ramp.interpolation="CONSTANT";e=r.color_ramp.elements;e[0].color=(*lo,1);e[1].position=.5;e[1].color=(.80,.82,.84,1);z=e.new(.57);z.color=(*hi,1);t.links.new(m.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs["Base Color"]);return x
two(JKT,"j",(.78,.05,.025),(.055,.06,.072))
class Skier:
    def __init__(s,jk=JKT,pn=PNT,hel=HEL,y=0): s.e=emp((0,y,0));s.k=(jk,pn,hel);s.o=[]
    def pose(s,x,k,z=0,look=0.,lean=0.,swing=0.):
        for o in s.o: bpy.data.objects.remove(o,do_unlink=True)
        a=set(bpy.data.objects);e=s.e;e.location=(x,e.location.y,z);jk,pn,hel=s.k
        hp=V((mx(-.02,0,k),0,mx(.965,.68,k)));ln=mx(.10,-.10,k)+lean;up=V((math.sin(ln),0,math.cos(ln)));ch=hp+up*.42;sh=hp+up*.50
        for x_ in(jk,):
            if x_.node_tree.nodes.get("YK"): x_.node_tree.nodes["YK"].outputs[0].default_value=sh.z-.17
        blob(cap(hp+up*.10,ch,.165,.185)+cap(ch+V((0,-.10,0)),ch+V((0,.10,0)),.155)+cap(sh+V((0,-.13,.0)),sh+V((0,.13,0)),.105)+cap(hp+up*.02+V((0,-.07,0)),hp+up*.02+V((0,.07,0)),.175),jk,.017,e,"jk",.028)
        blob(cap(sh+up*.05,sh+up*.13,.095),BUF,.014,e,"bf",.012)
        hd=sh+up*.13+V((.02,0,.13));h=emp(hd,e);h.rotation_euler=(0,.05-ln*.2,look)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.128,location=(-.005,0,.025));o=ob(hel,h);o.scale=(1.10,.96,1.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.096,location=(.030,0,-.055));o=ob(BUF,h);o.scale=(1,.92,1.05)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.112,location=(.042,0,-.008));o=ob(GOG,h);o.scale=(.92,.86,.50);bpy.ops.mesh.primitive_torus_add(location=(-.0,0,-.004),major_radius=.128,minor_radius=.016);o=ob(DRK,h);o.scale=(1.08,.96,1.3)
        L=[];B=[]
        for q in(-1,1):
            y=q*.115;h0=hp+V((0,y,-.02));fw=mx(.10,1.42,k)-(.0)+swing*q*.4;kn=h0+V((math.sin(fw),q*.03,-math.cos(fw)))*.42;sh_=mx(-.14,.10,k)+swing;an=kn+V((math.sin(sh_),0,-math.cos(sh_)))*.40
            L+=cap(h0,kn,.112,.088)+cap(kn,an+V((0,0,.05)),.088,.082);B+=cap(an+V((0,0,.05)),an+V((0,0,-.04)),.070)+cap(an+V((-.02,0,-.05)),an+V((.13,0,-.075)),.052,.045)
            t=an+V((.05,0,-.125));sk=emp(t,e);sk.rotation_euler=(0,(.0 if k<.5 else .10*ss(k,.5,1))-swing*.6,0);box((0,0,0),(1.25,.085,.016),SKI,sk,.006);o=box((.70,0,.045),(.20,.083,.014),SKI,sk,.005,rot=(0,-.46,0));box((-.02,0,.022),(.36,.07,.035),DRK,sk,.01)
            s1=sh+V((0,q*.19,-.02));el=s1+V((mx(.10,.12,k),q*.075,-.255));hn=el+V((.225,-q*.075,mx(.06,.02,k)));blob(cap(s1,el,.080,.072)+cap(el,hn,.070,.058),jk,.013,e,f"ar{q}",.018);blob(cap(hn,hn+V((.06,-q*.01,.005)),.052)+cap(hn+V((.05,-q*.02,.02)),hn+V((.085,-q*.03,.045)),.030),GLV,.010,e,f"gl{q}",.006)
            pt=hn+V((.06,-q*.01,.03));a_=V((mx(-.10,.52,k),q*.10,-1)).normalized();rod(pt+a_*-.10,pt+a_*(1.02 if k<.5 else .92),.0085,DRK,e,12)
        blob(L+cap(hp+V((0,-.08,0)),hp+V((0,.08,0)),.15),pn,.016,e,"pn",.022);blob(B,BTS,.012,e,"bt",0)
        s.o=[o for o in bpy.data.objects if o not in a]
# ---------- 둘레 ----------
def ground(sl=None):
    n=160;xs=np.linspace(-26,60,n*2);ys=np.linspace(-22,40,n);random.seed(3);X,Y=np.meshgrid(xs,ys,indexing="ij");rng=np.random.default_rng(4);Z=np.zeros_like(X)
    for i in range(26): a=rng.uniform(0,2*pi);k=rng.uniform(.25,2.2);Z+=np.sin((X*np.cos(a)+Y*np.sin(a))*k+rng.uniform(0,9))*.011/k**.6
    Z=Z*np.clip((np.abs(Y)-1.2)/2.5,.08,1)-.012
    if sl: Z+=sl(X,Y)
    v=np.stack([X,Y,Z],-1).reshape(-1,3);m=len(ys);F=[(i*m+j,i*m+m+j,i*m+m+j+1,i*m+j+1) for i in range(len(xs)-1) for j in range(m-1)];me=bpy.data.meshes.new("g");me.from_pydata(v.tolist(),[],F);me.polygons.foreach_set("use_smooth",np.ones(len(F),bool));me.update();o=bpy.data.objects.new("g",me);sc.collection.objects.link(o)
    x=bpy.data.materials.new("snow");x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];I=b.inputs;I["Base Color"].default_value=(.86,.89,.94,1);I["Roughness"].default_value=.62;I["Subsurface Weight"].default_value=.0
    co=t.nodes.new("ShaderNodeTexCoord");mp=t.nodes.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(.35,2.4,1);t.links.new(co.outputs["Object"],mp.inputs["Vector"]);n1=t.nodes.new("ShaderNodeTexNoise");n1.inputs["Scale"].default_value=3.2;n1.inputs["Detail"].default_value=9;n1.inputs["Roughness"].default_value=.68;t.links.new(mp.outputs[0],n1.inputs["Vector"]);n2=t.nodes.new("ShaderNodeTexNoise");n2.inputs["Scale"].default_value=55;n2.inputs["Detail"].default_value=4;t.links.new(co.outputs["Object"],n2.inputs["Vector"])
    a=t.nodes.new("ShaderNodeMath");a.operation="MULTIPLY_ADD";a.inputs[1].default_value=.16;t.links.new(n2.outputs[0],a.inputs[0]);t.links.new(n1.outputs[0],a.inputs[2]);u=t.nodes.new("ShaderNodeBump");u.inputs["Strength"].default_value=.75;u.inputs["Distance"].default_value=.10;t.links.new(a.outputs[0],u.inputs["Height"]);t.links.new(u.outputs[0],I["Normal"]);me.materials.append(x);return o
def treemesh():
    rng=random.Random(5);vs=[];fs=[];mi=[]
    for l in range(24):
        z=.7+l*.29;R=(1.62-.063*l)*1.0;n=46
        c=len(vs);vs.append((0,0,z+.62));ring=[]
        for i in range(n): a=2*pi*i/n;r=R*(1 if i%2 else .62)*rng.uniform(.74,1.14);vs.append((r*math.cos(a),r*math.sin(a),z-(.20 if i%2 else -.06)+rng.uniform(-.09,.09)))
        for i in range(n): fs.append((c,c+1+i,c+1+(i+1)%n))
    me=bpy.data.meshes.new("tr");me.from_pydata(vs,[],fs);me.update();x=bpy.data.materials.new("tr");x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];g=t.nodes.new("ShaderNodeNewGeometry");s=t.nodes.new("ShaderNodeSeparateXYZ");n=t.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=3.;co=t.nodes.new("ShaderNodeTexCoord");t.links.new(co.outputs["Object"],n.inputs["Vector"]);a=t.nodes.new("ShaderNodeMath");a.operation="ADD";t.links.new(g.outputs["Normal"],s.inputs[0]);t.links.new(s.outputs[2],a.inputs[0]);t.links.new(n.outputs[0],a.inputs[1]);r=t.nodes.new("ShaderNodeValToRGB");r.color_ramp.elements[0].position=.86;r.color_ramp.elements[1].position=1.10 if 0 else 1.0;r.color_ramp.elements[0].color=(.018,.036,.024,1);r.color_ramp.elements[1].color=(.62,.68,.74,1);t.links.new(a.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs["Base Color"]);b.inputs["Roughness"].default_value=.9;me.materials.append(x);return me
def trees(pts):
    me=treemesh()
    for x,y,z,s in pts: o=bpy.data.objects.new("tr",me);o.location=(x,y,z-.62*s);o.scale=(s,s,s*1.1);o.rotation_euler=(0,0,x*7);sc.collection.objects.link(o)
def backdrop(cam,look,img="mount.png",d=70,w=120,dz=0,flip=1,gain=1.0,crop=None):
    c=V(cam);l=V(look);f=(l-c);f.z=0;f.normalize();im=bpy.data.images.load(OD+img,check_existing=True);h=w*im.size[1]/im.size[0];p=c+f*d;s=V((f.y,-f.x,0))*flip;z0=dz;P=[p-s*w/2+V((0,0,z0)),p+s*w/2+V((0,0,z0)),p+s*w/2+V((0,0,z0+h)),p-s*w/2+V((0,0,z0+h))];me=bpy.data.meshes.new("bd");me.from_pydata([q[:] for q in P],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=q
    o=bpy.data.objects.new("bd",me);x=bpy.data.materials.new("bd");x.use_nodes=True;t=x.node_tree;t.nodes.clear();a=t.nodes.new("ShaderNodeOutputMaterial");e=t.nodes.new("ShaderNodeEmission");e.inputs[1].default_value=gain;i=t.nodes.new("ShaderNodeTexImage");i.image=im;t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],a.inputs[0]);me.materials.append(x);sc.collection.objects.link(o);o.visible_shadow=False;o.visible_diffuse=False;return o
def light(az=-40,el=32,sun=4.2,sky=.75):
    w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.40,.58,.86,1);b.inputs[1].default_value=sky
    s=bpy.data.lights.new("s","SUN");s.energy=sun;s.angle=.02;s.color=(1.,.93,.82);o=bpy.data.objects.new("s",s);o.rotation_euler=(math.radians(90-el),0,math.radians(az));sc.collection.objects.link(o)
def tyre(x,z,par=None):
    e=emp((x,0,z),par);bpy.ops.mesh.primitive_torus_add(location=(0,0,0),rotation=(pi/2,0,0),major_radius=.135,minor_radius=.055,major_segments=48,minor_segments=16);ob(RUB,e);rod((0,-.045,0),(0,.045,0),.105,WHT,e,40)
    for i in range(5): a=i*2*pi/5;rod((.06*math.cos(a),-.055,.06*math.sin(a)),(.06*math.cos(a),.055,.06*math.sin(a)),.014,DRK,e,16)
    rod((0,-.06,0),(0,.42,0),.022,STL,e);return e
def station(x0,x1,roof=True,cam_=True):
    T=[]
    if cam_:      # 누름 팔을 누르는 경사 쇠판
        for a,b in((x0-.05,x1),): box(((a+b)/2+.25,-.345,H+.335),(b-a-.5,.10,.022),SPR,None,.006);box((a+.02,-.345,H+.395),(.56,.10,.022),SPR,None,.006,rot=(0,.24,0))
    x=x0+.35
    while x<x1: T.append(tyre(x,H+.57));x+=.44
    box(((x0+x1)/2,.215,H+.150),(x1-x0,.10,.03),STL,None,.006);box(((x0+x1)/2,.275,H+.20),(x1-x0,.02,.13),GAL,None,.004);box((x0-.10,.215,H+.128),(.30,.10,.03),STL,None,.006,rot=(0,-.18,0))
    box(((x0+x1)/2,.46,H+.60),(x1-x0,.14,.30),BLU,None,.02);x=x0+.2
    while x<x1: box((x,.36,H+.32),(.05,.17,.34),GAL,None,.008);x+=1.3
    if roof:
        box(((x0+x1)/2,.35,H+1.12),(x1-x0+1.6,3.1,.16),WHT,None,.05);box(((x0+x1)/2,.35,H+1.02),(x1-x0+1.4,2.9,.06),DRK,None,.02);x=x0+.9
        while x<x1+.3: box((x,1.35,(H+1)/2),(.24,.30,H+1),BLU,None,.03);box((x,.9,H+.95),(.16,1.0,.14),BLU,None,.02);x+=3.4
        for y in(-1.17,1.87): box(((x0+x1)/2,y,H+1.14),(x1-x0+1.62,.05,.30),BLU,None,.01)
    return T
cam=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit="VERTICAL";cam.sensor_height=36;cam.clip_end=400
def look(p,q,mm,roll=0): co.location=p;co.rotation_euler=(V(q)-V(p)).to_track_quat("-Z","Y").to_euler();cam.lens=mm
def dof(p,q,fs): cam.dof.use_dof=True;cam.dof.focus_distance=(V(p)-V(q)).length;cam.dof.aperture_fstop=fs
sc.render.engine="CYCLES";c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1080,1920,PC;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=.42;sc.render.use_persistent_data=False
CUT=[0,77,122,146,177]        # A B C D 시작 장
def shot(f): return "ABCD"[max(i for i in range(4) if f>=CUT[i])]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"shots.py")).read())
SHN={shot(f) for f in FR};assert len(SHN)==1,"한 번에 한 장면만";K=SHN.pop();step=globals()["shot"+K]();import time
for f in FR:
    p=f"{out}/{f:04d}.png"
    if os.path.exists(p): continue
    t=time.time();step((f-CUT["ABCD".index(K)])/FPS,f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print(f,round(time.time()-t,1),"초",flush=True)
