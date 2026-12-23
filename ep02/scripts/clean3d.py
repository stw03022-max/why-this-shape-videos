"""밝고 깨끗한 설명용 3D 화풍 도구(블렌더 Cycles). 물건 하나를 크게, 낮빛, 깨끗한 도장, 핵심만 형광 표시.
import clean3d as C; C.reset(); C.day(); C.cam(...); C.render(path)"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector
V=Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine="CYCLES";c=s.cycles;c.device="CPU";c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.max_bounces=8;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=12;c.sample_clamp_indirect=6.;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
    c.caustics_reflective=c.caustics_refractive=False;s.render.use_persistent_data=True;s.view_settings.view_transform="Khronos PBR Neutral";s.view_settings.exposure=.10;return s
def _n(m): return m.node_tree.nodes,m.node_tree.links
def mat(name,col,rough=.4,metal=0.,coat=0.,emit=0.,alpha=1.,trans=0.,ior=1.45,var=.04,bump=0.,bscale=60.):
    """도장·금속·고무·유리. var 는 아주 옅은 색 얼룩(새것이지만 플라스틱 장난감처럼 안 보이게)"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n,l=_n(m);p=n["Principled BSDF"];p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal;p.inputs["Coat Weight"].default_value=coat;p.inputs["Coat Roughness"].default_value=.06;p.inputs["Transmission Weight"].default_value=trans;p.inputs["IOR"].default_value=ior;p.inputs["Alpha"].default_value=alpha;p.inputs["Base Color"].default_value=(*col,1)
    if emit: p.inputs["Emission Color"].default_value=(*col,1);p.inputs["Emission Strength"].default_value=emit
    if var or bump:
        tc=n.new("ShaderNodeTexCoord");t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=2.2;t.inputs["Detail"].default_value=9;l.new(tc.outputs["Object"],t.inputs["Vector"])
        if var:
            r=n.new("ShaderNodeMapRange");r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=1-var*2;r.inputs[4].default_value=1+var;l.new(t.outputs[0],r.inputs[0]);h=n.new("ShaderNodeHueSaturation");h.inputs["Color"].default_value=(*col,1);l.new(r.outputs[0],h.inputs["Value"]);l.new(h.outputs[0],p.inputs["Base Color"])
            q=n.new("ShaderNodeMapRange");q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=max(.02,rough-.08);q.inputs[4].default_value=rough+.08;l.new(t.outputs[0],q.inputs[0]);l.new(q.outputs[0],p.inputs["Roughness"])
        if bump: u=n.new("ShaderNodeTexNoise");u.inputs["Scale"].default_value=bscale;u.inputs["Detail"].default_value=6;l.new(tc.outputs["Object"],u.inputs["Vector"]);b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=bump;b.inputs["Distance"].default_value=.01;l.new(u.outputs[0],b.inputs["Height"]);l.new(b.outputs[0],p.inputs["Normal"])
    return m
def glow(name,col,power=3.,alpha=.55,rim=True):
    """핵심 표시용 형광 껍데기: 가장자리가 밝고 속이 비친다"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n,l=_n(m);n.clear();e=n.new("ShaderNodeEmission");e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=power;t=n.new("ShaderNodeBsdfTransparent");x=n.new("ShaderNodeMixShader");o=n.new("ShaderNodeOutputMaterial");x.inputs[0].default_value=alpha
    if rim: w=n.new("ShaderNodeLayerWeight");w.inputs[0].default_value=.35;r=n.new("ShaderNodeMapRange");r.inputs[3].default_value=alpha*.35;r.inputs[4].default_value=1.;l.new(w.outputs["Facing"],r.inputs[0]);l.new(r.outputs[0],x.inputs[0])
    l.new(t.outputs[0],x.inputs[1]);l.new(e.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
def link(name,bm,m,bev=0.,smooth=True,seg=3,angle=35):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for q in(m if isinstance(m,(list,tuple)) else [m]): me.materials.append(q)
    if smooth:
        me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(angle))
    if bev: b=o.modifiers.new("b","BEVEL");b.width=bev;b.segments=seg;b.limit_method="ANGLE";b.harden_normals=True
    return o
def rrect(w,h,r,n=10):
    P=[]
    for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1): t=math.radians(a+90*i/n);P.append((sx*(w/2-r)+r*math.cos(t),sy*(h/2-r)+r*math.sin(t)))
    return P
def prism(name,P,d0,d1,m,frame=None,bev=0.,seg=3):
    """평면 도형을 두께만큼 밀어낸 물체. frame(u,v,d)->xyz"""
    f=frame or(lambda u,v,d:(u,v,d));bm=bmesh.new();a=[bm.verts.new(f(u,v,d0)) for u,v in P];b=[bm.verts.new(f(u,v,d1)) for u,v in P];n=len(P);bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    return link(name,bm,m,bev,seg=seg)
def ring(name,Po,Pi,d0,d1,m,frame=None,bev=0.):
    f=frame or(lambda u,v,d:(u,v,d));bm=bmesh.new();n=len(Po);L=[[bm.verts.new(f(u,v,d)) for u,v in P] for P,d in((Po,d0),(Po,d1),(Pi,d1),(Pi,d0))]
    for k in range(4):
        A,B=L[k],L[(k+1)%4]
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    return link(name,bm,m,bev)
def surf(name,F,nu,nv,m,cu=False,cv=False,thick=0.,**k):
    """F(u,v)->xyz 곡면(0~1)"""
    bm=bmesh.new();G=[[bm.verts.new(F(i/(nu if cu else nu-1),j/(nv if cv else nv-1))) for j in range(nv)] for i in range(nu)]
    for i in range(nu if cu else nu-1):
        for j in range(nv if cv else nv-1): bm.faces.new((G[i][j],G[(i+1)%nu][j],G[(i+1)%nu][(j+1)%nv],G[i][(j+1)%nv]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);o=link(name,bm,m,**k)
    if thick: s=o.modifiers.new("s","SOLIDIFY");s.thickness=thick;s.offset=-1
    return o
def tube(name,P,r,m,res=5):
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True;s=c.splines.new("POLY");s.points.add(len(P)-1);s.points.foreach_set("co",[x for p in P for x in(*p,1.)]);o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def cut(o,*C):
    for c in C: b=o.modifiers.new("cut","BOOLEAN");b.operation="DIFFERENCE";b.solver="EXACT";b.object=c;c.hide_render=True;c.hide_viewport=True;c.display_type="WIRE"
def water(name,tint=(.52,.86,.97),deep=.13,ripple=.25):
    """비치는 물: 굴절 대신 색 있는 투명막 + 비스듬할수록 반사. 앞을 연 수조에서도 어두워지지 않는다"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n,l=_n(m);n.clear();t=n.new("ShaderNodeBsdfTransparent");t.inputs[0].default_value=(*tint,1);g=n.new("ShaderNodeBsdfGlossy");g.inputs["Roughness"].default_value=.04;d=n.new("ShaderNodeBsdfDiffuse");d.inputs[0].default_value=(.10,.48,.75,1);a=n.new("ShaderNodeMixShader");a.inputs[0].default_value=deep;l.new(t.outputs[0],a.inputs[1]);l.new(d.outputs[0],a.inputs[2])
    f=n.new("ShaderNodeFresnel");f.inputs[0].default_value=1.33;b=n.new("ShaderNodeMixShader");l.new(f.outputs[0],b.inputs[0]);l.new(a.outputs[0],b.inputs[1]);l.new(g.outputs[0],b.inputs[2]);o=n.new("ShaderNodeOutputMaterial");l.new(b.outputs[0],o.inputs[0]);q=n.new("ShaderNodeTexNoise");q.inputs["Scale"].default_value=3.;u=n.new("ShaderNodeBump");u.inputs["Strength"].default_value=ripple;l.new(q.outputs[0],u.inputs["Height"]);l.new(u.outputs[0],g.inputs["Normal"]);l.new(u.outputs[0],f.inputs["Normal"]);return m
def scatter(name,proto,M):
    """같은 물체를 여러 자리에(대갈못 등). M: 4x4 행렬 목록"""
    for i,m in enumerate(M): o=bpy.data.objects.new(f"{name}{i}",proto.data);bpy.context.collection.objects.link(o);o.matrix_world=m
def light(kind,loc,e,col=(1,1,1),size=1.,target=(0,0,0)):
    d=bpy.data.lights.new("빛",kind);d.energy=e;d.color=col
    if kind=="AREA": d.size=size
    elif kind=="SUN": d.angle=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new("빛",d);o.location=loc;bpy.context.collection.objects.link(o);o.rotation_euler=(V(target)-V(loc)).to_track_quat("-Z","Y").to_euler();return o
def day(top=(.10,.30,.72),low=(.62,.80,.95),sun=(4,-6,7),power=3.6,fill=1.,cloud=.8,cscale=2.2,seed=0.,warm=(1.,.93,.82)):
    """맑은 낮: 하늘 색 번짐 + 뭉게구름 + 부드러운 해"""
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n["Background"];g=n.new("ShaderNodeTexCoord");s=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Generated"],s.inputs[0]);r=n.new("ShaderNodeValToRGB");r.color_ramp.elements[0].color=(*low,1);r.color_ramp.elements[0].position=.0;r.color_ramp.elements[1].color=(*top,1);r.color_ramp.elements[1].position=.55;l.new(s.outputs[2],r.inputs[0]);out=r.outputs[0]
    if cloud:
        mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(1,1,2.6);mp.inputs["Location"].default_value=(seed,seed*.7,0);l.new(g.outputs["Generated"],mp.inputs[0]);t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=cscale;t.inputs["Detail"].default_value=12;t.inputs["Roughness"].default_value=.55;l.new(mp.outputs[0],t.inputs["Vector"]);q=n.new("ShaderNodeValToRGB");q.color_ramp.elements[0].position=.50;q.color_ramp.elements[1].position=.66;l.new(t.outputs[0],q.inputs[0]);k=n.new("ShaderNodeMath");k.operation="MULTIPLY";k.inputs[1].default_value=cloud;l.new(q.outputs[0],k.inputs[0]);x=n.new("ShaderNodeMix");x.data_type="RGBA";l.new(k.outputs[0],x.inputs[0]);l.new(out,x.inputs[6]);x.inputs[7].default_value=(1.,1.,1.,1);out=x.outputs[2]
    l.new(out,bg.inputs[0]);bg.inputs[1].default_value=fill;light("SUN",sun,power,warm,math.radians(3.5))
def studio(col=(.80,.86,.92),floor=True,power=1.,y=4.):
    """단색 둥근 배경(원리 그림용)"""
    m=mat("배경",col,.9,var=0.);w=bpy.data.worlds.new("w");bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(*col,1);w.node_tree.nodes["Background"].inputs[1].default_value=.55*power
    light("AREA",(-4,-5,6),420*power,(1.,.96,.90),4.);light("AREA",(5,-3,3),130*power,(.80,.90,1.),4.);light("AREA",(0,3,5),160*power,(1,1,1),3.)
def cam(loc,look,lens=40.,fstop=0.,focus=None,roll=0.):
    s=bpy.context.scene;o=s.camera
    if not o: d=bpy.data.cameras.new("c");o=bpy.data.objects.new("c",d);bpy.context.collection.objects.link(o);s.camera=o;d.sensor_fit="VERTICAL";d.sensor_height=36
    o.location=loc;q=(V(look)-V(loc)).to_track_quat("-Z","Y")
    if roll: q=q@V((0,0,1)).rotation_difference(V((0,0,1)));o.rotation_euler=q.to_euler();o.rotation_euler.rotate_axis("Z",roll)
    else: o.rotation_euler=q.to_euler()
    o.data.lens=lens;o.data.dof.use_dof=bool(fstop)
    if fstop: o.data.dof.aperture_fstop=fstop;o.data.dof.focus_distance=focus or(V(look)-V(loc)).length
def render(path,size=(1080,1920),spp=24):
    s=bpy.context.scene;s.cycles.samples=spp;s.render.resolution_x,s.render.resolution_y=size;s.render.filepath=path;s.render.image_settings.file_format="PNG";bpy.ops.render.render(write_still=True)
