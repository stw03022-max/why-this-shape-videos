"""물속 시험: 네모난 창 모서리가 갈라져 터진다. 속이 물로 찬 시험이라 공기 구름이 솟구치지 않게 거품은 적고 짧게 둔다. 한 번도 끊지 않는 카메라(전체 -> 못 하나 -> 터짐).
python burst_tank.py 폴더 [--frames 0:144 --step 1 --size 540x960 --spp 10]"""
import sys,os,math,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
import bpy,bmesh,clean3d as C,ep2_model as E
from mathutils import Vector as V,Matrix
R=E.R;FPS=24;N=156;F1,F2=50,82           # 갈라지기 시작, 터지는 순간
FOG=(.006,.040,.050);SUN=np.array((-.45,-.55,.75));SUN/=np.linalg.norm(SUN);rg=np.random.default_rng(7);W=[]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hu=lambda u,v,d=0.:np.stack(np.broadcast_arrays(u,-(R+d)*np.cos(.20+v/R),(R+d)*np.sin(.20+v/R)),-1)
def wet(m,grime=.5,ca=1.,k=.075):
    """물속처럼: 때 + 일렁이는 햇빛 무늬 + 멀수록 물빛"""
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    if not p: return m
    out=[x for x in n if x.type=="OUTPUT_MATERIAL"][0];b=p.inputs["Base Color"];g=n.new("ShaderNodeNewGeometry");src=b.links[0].from_socket if b.links else None
    t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=1.6;t.inputs["Detail"].default_value=10;t.inputs["Roughness"].default_value=.68;mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(3.2,1.2,.7);l.new(g.outputs["Position"],mp.inputs[0]);l.new(mp.outputs[0],t.inputs["Vector"])
    r=n.new("ShaderNodeMapRange");r.inputs[1].default_value=.38;r.inputs[2].default_value=.62;r.inputs[3].default_value=1-grime;r.inputs[4].default_value=1.02;l.new(t.outputs[0],r.inputs[0])
    h=n.new("ShaderNodeHueSaturation");h.inputs["Color"].default_value=b.default_value
    if src: l.new(src,h.inputs["Color"])
    l.new(r.outputs[0],h.inputs["Value"]);l.new(h.outputs[0],b)
    fog(m,k);return m
def fog(m,k=.075):
    n=m.node_tree.nodes;l=m.node_tree.links;out=[x for x in n if x.type=="OUTPUT_MATERIAL"][0];s=out.inputs[0].links[0].from_socket;c=n.new("ShaderNodeCameraData");e=n.new("ShaderNodeMath");e.operation="MULTIPLY";e.inputs[1].default_value=-1.;d2=n.new("ShaderNodeMath");d2.operation="MULTIPLY";d2.inputs[1].default_value=k*2.;l.new(c.outputs["View Distance"],d2.inputs[0]);d3=n.new("ShaderNodeMath");d3.operation="POWER";d3.inputs[1].default_value=1.8;l.new(d2.outputs[0],d3.inputs[0]);l.new(d3.outputs[0],e.inputs[0]);x=n.new("ShaderNodeMath");x.operation="EXPONENT";l.new(e.outputs[0],x.inputs[0]);o=n.new("ShaderNodeMath");o.operation="SUBTRACT";o.inputs[0].default_value=1;l.new(x.outputs[0],o.inputs[1]);lp=n.new("ShaderNodeLightPath");z=n.new("ShaderNodeMath");z.operation="MULTIPLY";l.new(o.outputs[0],z.inputs[0]);l.new(lp.outputs["Is Camera Ray"],z.inputs[1]);em=n.new("ShaderNodeEmission");em.inputs[0].default_value=(*FOG,1);em.inputs[1].default_value=1.7;w=n.new("ShaderNodeMixShader");l.new(z.outputs[0],w.inputs[0]);l.new(s,w.inputs[1]);l.new(em.outputs[0],w.inputs[2]);l.new(w.outputs[0],out.inputs[0])
def gobo():
    m=bpy.data.materials.new("빛막");m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();g=n.new("ShaderNodeTexCoord");q=n.new("ShaderNodeTexNoise");q.inputs["Scale"].default_value=.55;l.new(g.outputs["Object"],q.inputs["Vector"]);sc=n.new("ShaderNodeVectorMath");sc.operation="SCALE";sc.inputs[3].default_value=1.5;l.new(q.outputs["Color"],sc.inputs[0]);a=n.new("ShaderNodeVectorMath");a.operation="ADD";l.new(g.outputs["Object"],a.inputs[0]);l.new(sc.outputs[0],a.inputs[1]);o=[]
    for k,(sz,w) in enumerate(((.95,.050),(1.55,.038))):
        v=n.new("ShaderNodeTexVoronoi");v.voronoi_dimensions="4D";v.feature="F1";v.inputs["Scale"].default_value=sz;v2=n.new("ShaderNodeTexVoronoi");v2.voronoi_dimensions="4D";v2.feature="F2";v2.inputs["Scale"].default_value=sz
        for z in(v,v2): l.new(a.outputs[0],z.inputs["Vector"]);W.append(z.inputs["W"])
        d=n.new("ShaderNodeMath");d.operation="SUBTRACT";l.new(v2.outputs["Distance"],d.inputs[0]);l.new(v.outputs["Distance"],d.inputs[1]);r=n.new("ShaderNodeMath");r.operation="MULTIPLY";r.inputs[1].default_value=-1/w;l.new(d.outputs[0],r.inputs[0]);e=n.new("ShaderNodeMath");e.operation="EXPONENT";l.new(r.outputs[0],e.inputs[0]);o.append(e.outputs[0])
    b=n.new("ShaderNodeTexNoise");b.inputs["Scale"].default_value=.32;l.new(g.outputs["Object"],b.inputs["Vector"]);br=n.new("ShaderNodeMapRange");br.inputs[1].default_value=.42;br.inputs[2].default_value=.62;br.inputs[3].default_value=.015;br.inputs[4].default_value=.34;l.new(b.outputs[0],br.inputs[0])
    x=n.new("ShaderNodeMath");x.operation="ADD";l.new(o[0],x.inputs[0]);l.new(o[1],x.inputs[1]);y=n.new("ShaderNodeMath");y.operation="MULTIPLY_ADD";y.inputs[1].default_value=.62;l.new(x.outputs[0],y.inputs[0]);l.new(br.outputs[0],y.inputs[2]);c=n.new("ShaderNodeCombineColor");[l.new(y.outputs[0],c.inputs[k]) for k in range(3)];t=n.new("ShaderNodeBsdfTransparent");l.new(c.outputs[0],t.inputs[0]);u=n.new("ShaderNodeOutputMaterial");l.new(t.outputs[0],u.inputs[0])
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=30);o=C.link("빛막",bm,m,smooth=False);o.rotation_euler=V(SUN).to_track_quat("Z","Y").to_euler();o.location=SUN*14;o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
def surface():
    """아래에서 올려다본 물낯: 일렁이는 밝은 조각. 금속에도 비친다"""
    m=bpy.data.materials.new("물낯");m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();g=n.new("ShaderNodeNewGeometry");mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(.55,1.5,1);l.new(g.outputs["Position"],mp.inputs[0]);t=n.new("ShaderNodeTexNoise");t.noise_dimensions="4D";t.inputs["Scale"].default_value=1.7;t.inputs["Detail"].default_value=2.6;t.inputs["Distortion"].default_value=.45;l.new(mp.outputs[0],t.inputs["Vector"]);W.append(t.inputs["W"]);r=n.new("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.46;e[0].color=(.006,.030,.036,1);e[1].position=.86;e[1].color=(1.7,2.1,1.95,1);k=e.new(.58);k.color=(.05,.16,.17,1);r.color_ramp.interpolation='EASE';l.new(t.outputs[0],r.inputs[0]);em=n.new("ShaderNodeEmission");em.inputs[1].default_value=1.25;l.new(r.outputs[0],em.inputs[0]);o=n.new("ShaderNodeOutputMaterial");l.new(em.outputs[0],o.inputs[0]);fog(m,.042)
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=40);o=C.link("물낯",bm,m,smooth=False);o.location=(0,0,3.6);o.visible_shadow=False
def shafts():
    """햇살 기둥: 해 방향으로 길게 선 옅은 빛 띠"""
    m=bpy.data.materials.new("햇살");m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();u=n.new("ShaderNodeTexCoord");sp=n.new("ShaderNodeSeparateXYZ");l.new(u.outputs["Object"],sp.inputs[0])
    def M(op,a,b=None):
        z=n.new("ShaderNodeMath");z.operation=op;l.new(a,z.inputs[0])
        if b is not None: (l.new(b,z.inputs[1]) if hasattr(b,"links") else setattr(z.inputs[1],"default_value",b))
        return z.outputs[0]
    e=M("EXPONENT",M("MULTIPLY",M("POWER",M("ABSOLUTE",sp.outputs[0]),2.),-9.));f=M("MAXIMUM",M("MULTIPLY",M("ADD",sp.outputs[1],1.),.5),0.);a=M("MULTIPLY",e,M("MULTIPLY",M("POWER",f,1.5),M("POWER",M("MAXIMUM",M("SUBTRACT",M("MULTIPLY",f,-1.),-1.),0.),.55)));em=n.new("ShaderNodeEmission");em.inputs[0].default_value=(.45,.85,.85,1);l.new(M("MULTIPLY",a,.24),em.inputs[1]);t=n.new("ShaderNodeBsdfTransparent");d=n.new("ShaderNodeAddShader");l.new(t.outputs[0],d.inputs[0]);l.new(em.outputs[0],d.inputs[1]);o=n.new("ShaderNodeOutputMaterial");l.new(d.outputs[0],o.inputs[0])
    for i in range(13):
        bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1);o=C.link("햇살",bm,m,smooth=False);q=V(SUN);z=(V((-.6,-.9,.1))-q*V((-.6,-.9,.1)).dot(q)).normalized();o.rotation_euler=Matrix((q.cross(z),q,z)).transposed().to_euler();o.scale=(rg.uniform(.25,.8),3.6,1);o.location=V((rg.uniform(-6,6),rg.uniform(-2.6,2.4),3.6))-q*3.4;o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
def puff():
    m=bpy.data.materials.new("김");m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();w=n.new("ShaderNodeLayerWeight");w.inputs[0].default_value=.5;i=n.new("ShaderNodeMath");i.operation="SUBTRACT";i.inputs[0].default_value=1.;l.new(w.outputs["Facing"],i.inputs[1]);p=n.new("ShaderNodeMath");p.operation="POWER";p.inputs[1].default_value=2.4;l.new(i.outputs[0],p.inputs[0]);k=n.new("ShaderNodeMath");k.operation="MULTIPLY";k.inputs[1].default_value=.10;l.new(p.outputs[0],k.inputs[0]);d=n.new("ShaderNodeBsdfDiffuse");d.inputs[0].default_value=(.62,.70,.66,1);e=n.new("ShaderNodeEmission");e.inputs[0].default_value=(.62,.85,.86,1);e.inputs[1].default_value=.16;a=n.new("ShaderNodeAddShader");l.new(d.outputs[0],a.inputs[0]);l.new(e.outputs[0],a.inputs[1]);t=n.new("ShaderNodeBsdfTransparent");x=n.new("ShaderNodeMixShader");l.new(k.outputs[0],x.inputs[0]);l.new(t.outputs[0],x.inputs[1]);l.new(a.outputs[0],x.inputs[2]);o=n.new("ShaderNodeOutputMaterial");l.new(x.outputs[0],o.inputs[0]);return m
def metal(m):
    """물에 오래 잠긴 알루미늄 껍질: 세로 물때, 잔긁힘, 못 둘레 녹. 둥근 면의 방향을 식으로 구해 구멍을 뚫어도 얼룩지지 않는다"""
    n=m.node_tree.nodes;l=m.node_tree.links;p=n["Principled BSDF"];g=n.new("ShaderNodeNewGeometry");b=p.inputs["Base Color"];src=b.links[0].from_socket;t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=1.;t.inputs["Detail"].default_value=9;t.inputs["Roughness"].default_value=.7;mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(5.5,1.6,.55);l.new(g.outputs["Position"],mp.inputs[0]);l.new(mp.outputs[0],t.inputs["Vector"]);r=n.new("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.52;e[0].color=(0,0,0,1);e[1].position=.80;e[1].color=(.55,.55,.55,1);l.new(t.outputs[0],r.inputs[0]);x=n.new("ShaderNodeMix");x.data_type="RGBA";l.new(r.outputs[0],x.inputs[0]);l.new(src,x.inputs[6]);x.inputs[7].default_value=(.20,.115,.05,1);iv=n.new("ShaderNodeVectorMath");iv.operation="SCALE";l.new(x.outputs[2],iv.inputs[0]);l.new(iv.outputs[0],b)
    q=n.new("ShaderNodeTexNoise");q.inputs["Scale"].default_value=2.3;q.inputs["Detail"].default_value=8;l.new(g.outputs["Position"],q.inputs["Vector"]);z=n.new("ShaderNodeMapRange");z.inputs[1].default_value=.3;z.inputs[2].default_value=.7;z.inputs[3].default_value=.24;z.inputs[4].default_value=.50;l.new(q.outputs[0],z.inputs[0]);l.new(z.outputs[0],p.inputs["Roughness"]);p.inputs["Coat Weight"].default_value=0.
    h=n.new("ShaderNodeVectorMath");h.operation="MULTIPLY";h.inputs[1].default_value=(0,1,1);l.new(g.outputs["Position"],h.inputs[0]);hn=n.new("ShaderNodeVectorMath");hn.operation="NORMALIZE";l.new(h.outputs[0],hn.inputs[0]);sc=n.new("ShaderNodeTexNoise");sc.inputs["Scale"].default_value=1.;sc.inputs["Detail"].default_value=4;ms=n.new("ShaderNodeMapping");ms.inputs["Scale"].default_value=(4.,60.,60.);ms.inputs["Rotation"].default_value=(0,.5,0);l.new(g.outputs["Position"],ms.inputs[0]);l.new(ms.outputs[0],sc.inputs["Vector"]);bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=.10;bp.inputs["Distance"].default_value=.01;l.new(sc.outputs[0],bp.inputs["Height"]);d=n.new("ShaderNodeVectorMath");d.operation="DOT_PRODUCT";l.new(hn.outputs[0],d.inputs[0]);l.new(g.outputs["True Normal"],d.inputs[1]);c=n.new("ShaderNodeMapRange");c.name="가름";c.inputs[1].default_value=.985;c.inputs[2].default_value=.9995;l.new(d.outputs["Value"],c.inputs[0]);im=n.new("ShaderNodeMapRange");im.inputs[1].default_value=-.6;im.inputs[2].default_value=-.2;im.inputs[3].default_value=.22;im.inputs[4].default_value=1.;l.new(d.outputs["Value"],im.inputs[0]);l.new(im.outputs[0],iv.inputs[3]);w=n.new("ShaderNodeMix");w.data_type="VECTOR";l.new(c.outputs[0],w.inputs[0]);l.new(g.outputs["Normal"],w.inputs[4]);l.new(hn.outputs[0],w.inputs[5]);l.new(w.outputs[1],bp.inputs["Normal"]);l.new(bp.outputs[0],p.inputs["Normal"])
def bubble(name,white=.16,em=.35):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();t=n.new("ShaderNodeBsdfTransparent");d=n.new("ShaderNodeEmission");d.inputs[0].default_value=(.72,.95,1.,1);d.inputs[1].default_value=em;g=n.new("ShaderNodeBsdfGlossy");g.inputs["Roughness"].default_value=.12;a=n.new("ShaderNodeMixShader");a.inputs[0].default_value=.55;l.new(g.outputs[0],a.inputs[1]);l.new(d.outputs[0],a.inputs[2]);w=n.new("ShaderNodeLayerWeight");w.inputs[0].default_value=.25;r=n.new("ShaderNodeMapRange");r.inputs[3].default_value=white;r.inputs[4].default_value=1.;l.new(w.outputs["Facing"],r.inputs[0]);x=n.new("ShaderNodeMixShader");l.new(r.outputs[0],x.inputs[0]);l.new(t.outputs[0],x.inputs[1]);l.new(a.outputs[0],x.inputs[2]);o=n.new("ShaderNodeOutputMaterial");l.new(x.outputs[0],o.inputs[0]);return m
def cloud(name,m):
    p=bpy.data.pointclouds.new(name);p.materials.append(m);o=bpy.data.objects.new(name,p);bpy.context.collection.objects.link(o);o.visible_shadow=False;return o
def setc(o,P,r):
    p=o.data;p.resize(max(1,len(P)))
    if not len(P): P=np.array([[0,0,-99.]]);r=np.array([.001])
    p.attributes["position"].data.foreach_set("vector",P.astype("f4").ravel());q=p.attributes.get("radius") or p.attributes.new("radius","FLOAT","POINT");q.data.foreach_set("value",r.astype("f4"));p.update_tag()
# 금: 모서리에서 비스듬히 위로. 들쭉날쭉
K=56;S=np.linspace(0,1,K);DIR=np.array((math.cos(math.radians(52)),math.sin(math.radians(52))));NRM=np.array((-DIR[1],DIR[0]));L=1.22;WD=.33
_j=np.interp(S,np.linspace(0,1,15),np.r_[0,rg.normal(0,.020,13),0])+rg.normal(0,.0052,K)+.5*np.where(np.arange(K)%2,1,-1)*rg.uniform(0,.008,K)*rg.integers(0,2,K);CR=np.array((.186,.196))+S[:,None]*L*DIR+_j[:,None]*NRM
HG=lambda sg:np.array((.186,.196))+S[:,None]*L*DIR+sg*WD*NRM
def flap(sg,f):
    """한쪽 날개의 꼭짓점(K x T). f 화면 번호에 따라 벌어지고 말려 나간다"""
    T=18;t=np.linspace(0,1,T);front=sm(F1,F2-1,f)*1.02;run=np.clip((front-S)/.10,0,1);op=(1-math.exp(-max(0,f-F2)/5.5))*(1+.05*math.sin(max(0,f-F2)*.9)*math.exp(-max(0,f-F2)/14));env=np.sin(np.pi*np.clip(S*.93+.05,0,1))**.55*(1+.16*np.interp(S,np.linspace(0,1,9),rg0[:9] if sg>0 else rg0[9:]))
    th=op*env*(1.75 if sg>0 else 1.35);gap=run*sm(-.03,.05,S)*(.0026+.0125*sm(F1,F2,f)*(1-S))+op*.01;A=CR+sg*gap[:,None]*NRM;B=HG(sg);w=np.linalg.norm(A-B,axis=1);q=(1-t)[None]*w[:,None];k=np.maximum(th/w,1e-5)[:,None];lat=np.sin(k*q)/k;out=(1-np.cos(k*q))/k+run[:,None]*(1-t)[None]**3*.005*sm(0,.07,S)[:,None];D=(A-B)/w[:,None];U=B[:,None]+D[:,None]*lat[...,None];return hu(U[...,0],U[...,1],out)
rg0=np.random.default_rng(3).normal(0,1,18)
def seat(u,v):
    """평평할 때의 자리 (u,v) -> 어느 날개의 어디(sg,i,j 소수)"""
    b=None
    for sg in(1,-1):
        si=np.linspace(0,K-1,900);fi=lambda A:np.stack([np.interp(si,np.arange(K),A[:,k]) for k in(0,1)],1);H=fi(HG(sg));tt=np.linspace(0,1,260);P=H[:,None]*tt[None,:,None]+fi(CR)[:,None]*(1-tt)[None,:,None];d=np.hypot(P[...,0]-u,P[...,1]-v);i,j=np.unravel_index(d.argmin(),d.shape)
        if b is None or d.min()<b[0]: b=(d.min(),sg,float(si[i]),tt[j]*17)
    return b[1:]
def at(G,i,j):
    i0=min(int(i),K-2);j0=min(int(j),16);a,b=i-i0,j-j0;return G[i0,j0]*(1-a)*(1-b)+G[i0+1,j0]*a*(1-b)+G[i0,j0+1]*(1-a)*b+G[i0+1,j0+1]*a*b
def mats():
    M=E.mats();M["white"]=C.mat("흰도장",(.66,.69,.70),.33,coat=.4,var=.02,bump=.05,bscale=14);M["conc"]=C.mat("콘크리트",(.17,.185,.18),.92,var=.12,bump=.5,bscale=26);M["glass"]=C.mat("유리",(.004,.008,.010),.07,coat=.6,var=0.);M["steel"]=C.mat("받침철",(.16,.17,.17),.45,metal=.6,var=.12,bump=.25,bscale=60);M["pipe"]=C.mat("관",(.30,.33,.34),.4,metal=.8,var=.1,bump=.2);M["red"]=C.mat("밸브",(.55,.05,.03),.4,coat=.3);M["torn"]=C.mat("찢긴면",(.80,.82,.84),.30,metal=.6,var=.03);M["rib"]=C.mat("뼈",(.28,.40,.26),.5,metal=.2,var=.08);return M
def scene():
    s=C.reset();M=mats();s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=10;s.cycles.adaptive_threshold=.06
    o,_=E.hull(M,-6.2,6.2,E.SQ,thick=.012);_z=np.linspace(0,1,14)[1:-1,None];strip=np.vstack([HG(1),HG(1)[-1]*(1-_z)+HG(-1)[-1]*_z,HG(-1)[::-1],HG(-1)[0]*(1-_z)+HG(1)[0]*_z]);C.cut(o,C.prism("구멍",[tuple(p) for p in strip],-.12,.12,M["dark"],E.onhull(0,.20)));so=[m_ for m_ in o.modifiers if m_.type=="SOLIDIFY"];[setattr(m_,"show_viewport",False) for m_ in so];bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(math.hypot(v.co.y,v.co.z)-R)>.02],context="VERTS");bm.to_mesh(me);bm.free()   # 뚫을 때 따라온 구멍 벽 지우기
    [o.modifiers.remove(m_) for m_ in list(o.modifiers)];o.data=me;z=o.modifiers.new("s","SOLIDIFY");z.thickness=.012;z.offset=-1;q_=o;k_=q_.modifiers.new("e","EDGE_SPLIT");k_.split_angle=math.radians(40)
    hsk=o.data.materials[0];metal(hsk);r_=[x for x in hsk.node_tree.nodes if x.type=="VALTORGB"]
    for k_,r in enumerate(r_[:3]):
        for e_ in r.color_ramp.elements:
            blue=e_.position>.40 and e_.position<.46
            e_.color=[(.004,.016,.075,1) if blue else (.56,.57,.57,1),(.3,.3,.3,1),(0,0,0,1) if blue else (.92,.92,.92,1)][k_]
    own=hsk.copy();n_=own.node_tree;c_=n_.nodes['가름'];ln_=n_.nodes.new('ShaderNodeVectorMath');ln_.operation='LENGTH';n_.links.new([x for x in n_.nodes if x.type=='VECT_MATH' and x.operation=='MULTIPLY'][0].outputs[0],ln_.inputs[0]);n_.links.new(ln_.outputs['Value'],c_.inputs[0]);c_.inputs[1].default_value=R-.006;c_.inputs[2].default_value=R-.005;a_=[x for x in n_.nodes if x.type=="ATTRIBUTE"][0];g_=n_.nodes.new("ShaderNodeNewGeometry");x_=n_.nodes.new("ShaderNodeSeparateXYZ");n_.links.new(g_.outputs["Position"],x_.inputs[0]);[n_.links.new(x_.outputs[2],k_.to_socket) for k_ in list(a_.outputs["Fac"].links)];o.data.materials[0]=own
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=.0125);big=C.link("나사",bm,M["alud"]);big.location=(0,0,-99);T=[]
    for x in _:
        Q=np.array(C.rrect(E.SQ[0]+.028,E.SQ[1]+.028,.07,14));d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[Q,Q[:1]],axis=0).T))]
        for z in np.linspace(0,d[-1],21)[:-1]: k=min(np.searchsorted(d,z,"right")-1,len(Q)-1);w=(z-d[k])/max(d[k+1]-d[k],1e-9);u=Q[k]*(1-w)+Q[(k+1)%len(Q)]*w;T.append(Matrix.Translation(tuple(hu(x+u[0],u[1],.008)))@Matrix.Diagonal((1,.5,1,1)))
    C.scatter("나사",big,T)
    pth=lambda p:sum((a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0] for a,b in zip(strip,np.roll(strip,-1,0)))%2
    prm=[q for q in bpy.data.objects if q.name=="못"][0];prm.data.materials[0]=M["alud"];rv=[];uv=lambda p:(p[0],(math.atan2(p[2],-p[1])-.20)*R)
    for q in [q for q in bpy.data.objects if q.name.startswith("못") and q.location.z>-50]:
        if q.location.y<0 and pth(uv(q.location)): rv.append((*seat(*uv(q.location)),q))
    sm_=[]
    for q in [q for q in bpy.data.objects if q.name.startswith("이음")]:
        P=[tuple(p.co)[:3] for p in q.data.splines[0].points]
        if P[0][1]>0 or not any(pth(uv(p)) for p in P): continue
        x=P[0][0];bpy.data.objects.remove(q);run=[];cur=None
        for a_ in np.linspace(-1.3,1.85,260):
            p=(x,-(R+.0002)*math.cos(a_),(R+.0002)*math.sin(a_));k=seat(*uv(p)) if pth(uv(p)) else None;tag=k[0] if k else 0
            if tag!=cur: run.append((tag,[]));cur=tag
            run[-1][1].append((p,k))
        for tag,z in run:
            if len(z)<2: continue
            c=C.tube("이음",[p for p,_k in z],.0028,M["dark"],1)
            if tag: sm_.append((tag,[k for _p,k in z],c))
    for sg in(1,-1):   # 날개판과 몸통 사이 가는 틈 뒤를 받치는 띠
        H=HG(sg);H=np.vstack([H[0]-DIR*.02,H,H[-1]+DIR*.02]);bm=bmesh.new();e_=[[bm.verts.new(hu(*(h+w_*NRM),-.0035)) for h in H] for w_ in(-.014,.014)];[bm.faces.new((e_[0][i],e_[0][i+1],e_[1][i+1],e_[1][i])) for i in range(len(H)-1)];C.link("받침띠",bm,o.data.materials[0])
    fl=[]
    for sg in(1,-1):
        G=flap(sg,0);bm=bmesh.new();vs=[[bm.verts.new(p) for p in row] for row in G];[bm.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1])) for i in range(K-1) for j in range(G.shape[1]-1)];q=C.link("날개조각",bm,[hsk,M["torn"]]);(q.data.flip_normals() if sum(p_.normal.y for p_ in q.data.polygons)>0 else None);a=q.data.attributes.new("h","FLOAT","POINT");a.data.foreach_set("value",[v.co.z for v in q.data.vertices]);z=q.modifiers.new("s","SOLIDIFY");z.thickness=.007;z.offset=-1;z.material_offset_rim=1;q_=q;k_=q_.modifiers.new("e","EDGE_SPLIT");k_.split_angle=math.radians(40);fl.append((sg,q))
    for x in np.arange(-5.865,6,.51): C.tube("갈비",[(x,-(R-.07)*math.cos(t),(R-.07)*math.sin(t)) for t in np.linspace(-1.5,1.9,60)],.022,M["rib"],2)
    for t in [z for z in np.arange(-.2,1.5,.16) if abs(z)>.18]: C.tube("세로뼈",[(-6,-(R-.035)*math.cos(t+.2),(R-.035)*math.sin(t+.2)),(6,-(R-.035)*math.cos(t+.2),(R-.035)*math.sin(t+.2))],.012,M["rib"],2)
    for x in(-6.2,6.2): C.surf("막음",lambda u,v:(x+(.5 if x>0 else -.5)*math.cos(u*math.pi/2),-R*math.sin(u*math.pi/2)*math.cos(2*math.pi*v),R*math.sin(u*math.pi/2)*math.sin(2*math.pi*v)),20,96,M["alu"],cv=True)
    # 수조: 콘크리트 벽과 바닥, 관, 사다리, 등, 밸브
    C.prism("바닥",[(-16,-9),(16,-9),(16,3.4),(-16,3.4)],-2.9,-2.6,M["conc"]);C.prism("뒷벽",[(-16,-2.9),(16,-2.9),(16,7),(-16,7)],3.0,3.4,M["conc"],lambda u,v,d:(u,d,v))
    for x in(-13.5,13.5): C.prism("옆벽",[(-20,-2.9),(3.4,-2.9),(3.4,7),(-20,7)],x-.1,x+.1,M["conc"],lambda u,v,d:(d,u,v))
    for x in np.arange(-15,15.1,2.5): C.prism("벽기둥",[(-.22,-2.6),(.22,-2.6),(.22,7),(-.22,7)],2.75,3.1,M["conc"],lambda u,v,d,x=x:(x+u,d,v),.03)
    for z,r in((-1.9,.16),(-1.45,.09),(1.95,.13),(2.3,.06),(2.45,.06)): C.tube("관",[(-16,2.62,z),(16,2.62,z)],r,M["pipe"],4)
    for x in np.arange(-13.7,14,2.5):
        C.tube("선관",[(x,2.6,-2.6),(x,2.6,2.0)],.07,M["pipe"],4);t=np.linspace(0,2*math.pi,24);C.tube("밸브",[(x+.2*math.cos(a),2.36,-1.0+.2*math.sin(a)) for a in t],.03,M["red"],3)
        for z in(-1.9,1.95): C.tube("이음쇠",[(x-.12,2.62,z),(x+.12,2.62,z)],.22,M["pipe"],5)
    for x in(-9.,4.2):
        for dx in(-.22,.22): C.tube("사다리",[(x+dx,2.5,-2.6),(x+dx,2.5,7)],.03,M["steel"],3)
        for z in np.arange(-2.4,7,.3): C.tube("사다리",[(x-.22,2.5,z),(x+.22,2.5,z)],.02,M["steel"],2)
    for x in np.arange(-5.1,5.2,2.04): # 받침대: 몸통을 감싸는 안장 + 버팀대
        P=[(-1.75,-2.6),(1.75,-2.6)]+[(1.57*math.sin(t),-1.57*math.cos(t)) for t in np.linspace(1.15,-1.15,30)];C.prism("받침대",P,-.07,.07,M["steel"],lambda u,v,d,x=x:(x+d,u,v),.012);C.prism("받침날",[(-1.85,-2.6),(1.85,-2.6),(1.85,-2.5),(-1.85,-2.5)],-.2,.2,M["steel"],lambda u,v,d,x=x:(x+d,u,v),.01)
        for z in np.linspace(-1.2,1.2,7): q=C.surf("볼트",lambda u,v:(x-.075+.0,1.62*math.sin(z*.9)+.035*u*math.cos(6.283*v),-1.75-.0+.035*u*math.sin(6.283*v)),3,8,M["pipe"],cv=True)
    for y in(-1.5,1.5): C.tube("버팀",[(-5.6,y,-2.45),(5.6,y,-2.45)],.07,M["steel"],4)
    for x in(-5.8,5.8): C.tube("호스",[(x,-.3,-1.4),(x*1.08,-1.2,-2.0),(x*1.2,-2.4,-2.45),(x*1.1,-4.5,-2.5),(x*.8,-7,-2.5)],.09,M["rub"],4)
    for i in range(60): x,y=rg.uniform(-9,9),rg.uniform(-7,2.6);r=rg.uniform(.02,.10);C.surf("자갈",lambda u,v:(x+r*math.sin(math.pi*u)*math.cos(6.283*v),y+r*math.sin(math.pi*u)*math.sin(6.283*v)*.8,-2.6+r*.6*math.cos(math.pi*u)),7,9,M["conc"],cv=True)
    for m in bpy.data.materials:
        if m.name.startswith(("힘",)): continue
        wet(m,.62 if m.name.startswith(("콘","받침")) else .42,.35 if m.name.startswith(("유리","고무","틈")) else 1.)
    w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.02,.10,.12,1);b.inputs[1].default_value=.32
    C.light("SUN",tuple(SUN*10),21.,(1.,.97,.84),math.radians(.12));gobo();surface();shafts();s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.38
    sp=C.light("POINT",(.45,-.7,.75),0.,(.75,1.,1.),.15);return fl,(rv,sm_),sp,cloud("거품",bubble("거품",.10,.30)),cloud("작은거품",bubble("작은거품",.45,.42)),cloud("먼지",bubble("먼지",.6,.16)),cloud("김",puff())
# 카메라: 멀리 -> 모서리 못 하나 -> 터지며 물러남
def camera(f):
    c=hu(.20,.215)+0;tip=CR[min(K-1,int(sm(F1,F2,f)*K*.55))];tp=hu(*tip)
    A=np.array((-8.6,-4.6,-.55));B=np.array((-.30,-2.40,.60));Cc=np.array((.08,-2.34,.80));D=np.array((-.55,-3.75,1.0))
    if f<F1: u=f/F1;e=1-(1-u)**2.2;e=.12*u+.88*e;m=A*(1-e)+B*e+np.array((0,-.5,.1))*math.sin(math.pi*e);look=np.array((-1.2,-.6,.75))*(1-e)+c*e;ln=25+13*e
    elif f<F2: u=sm(F1-6,F2,f);m=B*(1-u)+Cc*u;look=c*(1-u)+(.56*c+.44*tp)*u;ln=38+3*u
    else:
        u=1-math.exp(-(f-F2)/9);m=Cc*(1-u)+D*u;look=(.56*c+.44*hu(*CR[int(K*.55)-1]))*(1-u)+hu(.42,.52)*u;ln=41-3*u;a=.055*math.exp(-(f-F2)/9);m=m+a*np.array((math.sin(f*2.9),math.sin(f*3.7+1),math.sin(f*4.3+2)));look=look+.7*a*np.array((math.sin(f*3.3+2),0,math.sin(f*2.6)))
    return m,look,ln,.10*math.sin(f*.03)+.10*(1-min(f/F1,1))
# 거품 씨앗
NB=4200;b0=F2+np.r_[rg.exponential(1.6,NB//2),rg.exponential(4.5,NB-NB//2)];bs=rg.beta(1.3,1.5,NB);bd=rg.normal(0,1,(NB,3));bd/=np.linalg.norm(bd,axis=1)[:,None];bl=rg.gamma(2.2,.42,NB);br=np.clip(rg.lognormal(-5.15,.55,NB),.0020,.028);bp=rg.uniform(0,6.28,(NB,3))
NS=1000;rgx=rg.normal(0,.05,NS);sx=rg.choice(np.arange(-5.6,5.7,.51),NS);sa=rg.uniform(-.2,1.4,NS);st=rg.uniform(-60,N,NS);sr=np.clip(rg.lognormal(-5.0,.5,NS),.003,.02)
DU=np.c_[rg.uniform(-7,6,5200),rg.uniform(-7,2.5,5200),rg.uniform(-2.4,3.6,5200)];DR=rg.uniform(.0012,.0042,5200);NEAR=np.c_[rg.uniform(-1.6,1.4,900),rg.uniform(-3.6,-1.7,900),rg.uniform(-.3,1.6,900)]
def bubbles(f,cam):
    a=f-b0;k=(a>0);src=hu(np.interp(bs,S,CR[:,0]),np.interp(bs,S,CR[:,1]));nm=hu(np.interp(bs,S,CR[:,0]),np.interp(bs,S,CR[:,1]),1.)-src;d=nm+.62*bd;age=np.maximum(a,0)/FPS;P=src+d*(bl*(1-np.exp(-3.4*age))*1.25)[:,None];P[:,2]+=.55*age+.35*age**2;P+=.10*np.minimum(age*2,1)[:,None]*np.stack([np.sin(bp[:,i]+P[:,(i+1)%3]*5+age*4) for i in range(3)],1);r=br*(1+.6*np.minimum(age*3,1));k&=np.linalg.norm(P-cam,axis=1)>.42+r*22
    if f>=F1: # 갈라지는 동안 새어 나오는 가는 거품
        g=np.arange(0,300);t=(f-F1)-g*.108-0;q=t>0;fs=sm(F1,F2-1,F1+g*.108);s2=(g*.618%1)*fs;o=hu(np.interp(s2,S,CR[:,0]),np.interp(s2,S,CR[:,1]),.012);ag=np.maximum(t,0)/FPS;o=o+np.stack([.03*np.sin(g+ag*7),-.10*np.minimum(ag*3,1)*(1+.5*np.sin(g*3.)),.42*ag+.02*np.cos(g*2+ag*6)],1);P=np.vstack([P[k],o[q]]);r=np.r_[r[k],(.0016+.0042*(g*.377%1)**2)[q]]
    else: P,r=P[k],r[k]
    ag=((f-st)%70)/FPS;q=np.stack([sx+rgx+.05*np.sin(sa*30+ag*5),-(R+.02+.10*ag)*np.cos(sa),(R+.02)*np.sin(sa)+.62*ag],1);return P,r,q,sr*(ag<2.5)+1e-4
PN=420;pb=F2+np.r_[rg.exponential(1.8,PN//2),rg.exponential(4.,PN//2)];ps=rg.beta(1.3,1.5,PN);pd=rg.normal(0,1,(PN,3));pl=rg.gamma(2.4,.30,PN);pr_=rg.uniform(.035,.105,PN)
def puffs(f,cam):
    a=f-pb;age=np.maximum(a,0)/FPS;s0=hu(np.interp(ps,S,CR[:,0]),np.interp(ps,S,CR[:,1]));nm=hu(np.interp(ps,S,CR[:,0]),np.interp(ps,S,CR[:,1]),1.)-s0;P=s0+(nm+.33*pd)*(pl*(1-np.exp(-3.2*age)))[:,None];P[:,2]+=.55*age+.4*age**2;r=pr_*(.35+1.4*np.minimum(age,1.2))*np.clip((1.3-age)/.6,0,1)+1e-4;k=(a>0)&(np.linalg.norm(P-cam,axis=1)>r+1.9)&(age<1.3);return P[k],r[k]
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{N}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="540x960");a.add_argument("--spp",type=int,default=10);a=a.parse_args();os.makedirs(a.out,exist_ok=True);t=time.time();fl,rv,sp,c1,c2,c3,c4=scene();print("만들기",round(time.time()-t,1),flush=True)
    s=bpy.context.scene;s.render.use_persistent_data=False;x,y=map(int,a.frames.split(":"))
    for f in(map(int,a.list.split(",")) if a.list else range(x,y,a.step)):
        p=f"{a.out}/{f:04d}.png"
        if os.path.exists(p): continue
        t=time.time();G={}
        for sg,q in fl: G[sg]=flap(sg,f);q.data.vertices.foreach_set("co",G[sg].astype("f4").ravel());q.data.update()
        for sg,i,j,q in rv[0]:
            g=G[sg];a_=at(g,i,j);e1=at(g,min(i+1,K-1),j)-at(g,max(i-1,0),j);e2=at(g,i,min(j+1,17))-at(g,i,max(j-1,0));nn=np.cross(e1,e2);rad=a_*np.array((0,1,1))
            if f<F2 and nn@rad<0 or f>=F2 and nn@np.cross(at(flap(sg,0),i,j)*0+e1,e2)*(1 if q.get("s",1)>0 else -1)<0: nn=-nn
            if f<F2: q["s"]=1 if np.cross(e1,e2)@nn>0 else -1
            nn/=np.linalg.norm(nn)+1e-9;q.location=a_;q.rotation_mode="QUATERNION";q.rotation_quaternion=V(nn).to_track_quat("Y","Z");q.scale=(1,.35,1)
        for sg,k,c in rv[1]: c.data.splines[0].points.foreach_set("co",[x for z in k for x in(*at(G[sg],z[1],z[2]),1.)]);c.data.update_tag()
        for w in W: w.default_value=f*.045
        m,lk,ln,ro=camera(f);C.cam(tuple(m),tuple(lk),ln,0.,None,ro);P,r,Q,qr=bubbles(f,m);big=r>.011;setc(c1,P[big],r[big]);setc(c2,np.vstack([P[~big],Q]),np.r_[r[~big],qr]);du=np.vstack([DU,NEAR])+np.array((.05,.02,.03))*(f/FPS);kk=np.linalg.norm(du-m,axis=1)>.35;setc(c3,du[kk],np.r_[DR,np.full(900,.0011)][kk]);setc(c4,*puffs(f,m));sp.data.energy=12*float(sm(F2-2,F2+4,f))
        C.render(p,tuple(map(int,a.size.split("x"))),a.spp);print(f,round(time.time()-t,1),"초",flush=True)
if __name__=="__main__": main()
