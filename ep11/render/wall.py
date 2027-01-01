"""벽 안쪽: 벽돌이 터지며 차 꽁무니가 들어온다. python wall.py 나갈폴더 장들(0,5,..|0-60:2) [크기%] [샘플] [칸수]
벽은 y=0, 방 안은 y<0(카메라 쪽). 무너지는 벽돌은 강체 계산"""
import bpy,math,sys,random,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from dial import mat,obj,setup
R=random.Random(5);CX,CZ,TH=.24,.075,.11;N0=5;rad=math.radians;SC=bool(os.environ.get("SC"));CAR=os.environ.get("CAR","/tmp/claude-0/s/884718978746/scratchpad/gr/g/rear.png")
def ry(f):
    """차 꽁무니 끝 y. f = 장 번호"""
    t=(f-N0)/24
    return .05-5.6*t if t<0 else .05-1.02*(1-math.exp(-5.6*t/1.02))+.05*math.exp(-3*max(0,t-.45))*math.sin(max(0,t-.45)*16)*(t>.45)
def brickmat():
    M=mat("br",(.40,.15,.10),.9,0,0,.5);t=M.node_tree;b=t.nodes["Principled BSDF"];oi=t.nodes.new("ShaderNodeObjectInfo");cr=t.nodes.new("ShaderNodeValToRGB");e=cr.color_ramp.elements;e[0].color=(.20,.065,.045,1);e[1].color=(.50,.21,.13,1);q=e.new(.55);q.color=(.36,.12,.075,1);t.links.new(oi.outputs["Random"],cr.inputs[0])
    z=t.nodes.new("ShaderNodeTexNoise");z.inputs["Scale"].default_value=14;z.inputs["Detail"].default_value=9;mx=t.nodes.new("ShaderNodeMix");mx.data_type="RGBA";mx.blend_type="MULTIPLY";mx.inputs[0].default_value=.55;cc=t.nodes.new("ShaderNodeValToRGB");cc.color_ramp.elements[0].position=.3;cc.color_ramp.elements[1].position=.7;cc.color_ramp.elements[0].color=(.25,.22,.2,1);tc=t.nodes.new("ShaderNodeTexCoord");ad=t.nodes.new("ShaderNodeVectorMath");t.links.new(tc.outputs["Object"],ad.inputs[0]);t.links.new(oi.outputs["Location"],ad.inputs[1]) if False else None;t.links.new(ad.outputs[0],z.inputs["Vector"]);t.links.new(z.outputs[0],cc.inputs[0]);t.links.new(cr.outputs[0],mx.inputs[6]);t.links.new(cc.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],b.inputs["Base Color"]);return M
def skymat():
    M=bpy.data.materials.new("sky");M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new("ShaderNodeOutputMaterial");e=t.nodes.new("ShaderNodeEmission");t.links.new(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=1.5;p=os.path.join(os.path.dirname(CAR),"../o/street1.png");i=t.nodes.new("ShaderNodeTexImage");i.image=bpy.data.images.load(os.path.abspath(p));tc=t.nodes.new("ShaderNodeTexCoord");mp=t.nodes.new("ShaderNodeMapping");t.links.new(tc.outputs["Generated"],mp.inputs[0]);mp.inputs["Rotation"].default_value=(rad(90),0,0) if 0 else (0,0,0);s=t.nodes.new("ShaderNodeSeparateXYZ");c=t.nodes.new("ShaderNodeCombineXYZ");t.links.new(mp.outputs[0],s.inputs[0]);t.links.new(s.outputs[0],c.inputs[0]);r=t.nodes.new("ShaderNodeMapRange");r.inputs[3].default_value=.30;r.inputs[4].default_value=.95;t.links.new(s.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],c.inputs[1]);t.links.new(c.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],e.inputs[0]);return M
def boxmesh(n,w,ms,rough=.004):
    """벽돌 + 뒤로 조금 물러난 줄눈"""
    v=[];f=[];mi=[]
    def bx(a,b,m,j):
        o=len(v);[v.append([c+(R.uniform(-j,j)) for c in (x,y,z)]) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])];f.extend([tuple(o+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]);mi.extend([m]*6)
    bx((-w/2+.006,-TH/2,-CZ/2+.006),(w/2-.006,TH/2,CZ/2-.006),0,rough);bx((-w/2,-TH/2+.012,-CZ/2),(w/2,-TH/2+.026,CZ/2),1,.002)
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);[me.materials.append(m) for m in ms];me.update();[setattr(p,"material_index",k) for p,k in zip(me.polygons,mi)];return me
def build(nf=64):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_start=0;S.frame_end=nf
    W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;W.node_tree.nodes["Background"].inputs[0].default_value=(.55,.68,.9,1);W.node_tree.nodes["Background"].inputs[1].default_value=.16
    br=brickmat();mo=mat("mo",(.25,.17,.13),.95,0,0,.6);M1=[boxmesh(f"b{i}",CX,(br,mo)) for i in range(8)];M2=[boxmesh(f"h{i}",CX/2,(br,mo)) for i in range(8)];col=bpy.context.collection;act=[];sta=[]
    for r in range(64):
        z=CZ*(r+.5)
        for k in range(-11,12):
            x=CX*(k+.5*(r%2));e=(x/1.22)**2+(max(0,z-.35)/1.05)**2
            live=e<1+(R.uniform(-.16,.16) if z<1.05 else R.uniform(-.04,.04));half=live and R.random()<.35
            for h in((-CX/4,CX/4) if half else (0,)):
                o=bpy.data.objects.new("b",R.choice(M2 if half else M1));o.location=(x+h,0,z);col.objects.link(o);(act if live else sta).append(o)
                d=o.modifiers.new("b","BEVEL");d.width=.006;d.segments=2;d.limit_method="ANGLE"
    # 바닥, 차 몸(보이지 않는 충돌체)
    co=mat("co",(.34,.33,.31),.75,0,0,.25);bpy.ops.mesh.primitive_plane_add(size=14,location=(0,-5,0));fl=bpy.context.object;fl.data.materials.append(co)
    def kin(w,d,z0,z1,back):
        bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(w,d,z1-z0);o.hide_render=True
        for f in range(-1,nf+1): o.location=(0,ry(f)+back+d/2,(z0+z1)/2);o.keyframe_insert("location",frame=f)
        return o
    K=[kin(1.86,3.,.28,.90,.0),kin(1.62,2.4,.85,.96,.18),kin(1.40,2.,1.0,1.46,.95)]
    bpy.ops.rigidbody.world_add();w=S.rigidbody_world;w.substeps_per_frame=12;w.solver_iterations=24;w.point_cache.frame_start=0;w.point_cache.frame_end=nf;bc=bpy.data.collections.new("RB");w.collection=bc
    for o in act+[s for s in sta if abs(s.location.x)<1.9 and s.location.z<2.0]+K+[fl]: bc.objects.link(o)
    for o in act+[s for s in sta if s.name in bc.objects]+K+[fl]:
        q=o.rigid_body
        if q is None: bpy.context.view_layer.objects.active=o;bpy.ops.rigidbody.object_add();q=o.rigid_body
        q.collision_shape="BOX" if o is not fl else "MESH";q.friction=.75;q.restitution=.06;q.use_margin=True;q.collision_margin=.0015
        if o in act: q.type="ACTIVE";q.mass=2.;q.use_deactivation=True;q.kinematic=True;q.keyframe_insert('kinematic',frame=0);q.keyframe_insert('kinematic',frame=N0-1);q.kinematic=False;q.keyframe_insert('kinematic',frame=N0);q.linear_damping=.06;q.angular_damping=.12
        else: q.type="PASSIVE";q.kinematic=o in K
    # 보이는 차: 사진을 앞에서 비춘 굽은 판
    if os.path.exists(CAR):
        im=bpy.data.images.load(CAR);Wm=2.0;Hm=Wm*im.size[1]/im.size[0];n=60;v=[];f=[];uv=[]
        for j in range(n+1):
            for i in range(n+1):
                x=(i/n-.5)*Wm;z=j/n*Hm;u=abs(x)/(Wm/2);bk=.16*u**4+(.10*max(0,z-.55)/.4 if z<.95 else .10+2.2*(z-.95) if z<1.25 else .76+.5*(z-1.25));bk-=.10*math.exp(-((z-.47)/.09)**2);v.append((x,bk,z))
        for j in range(n):
            for i in range(n): a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
        me=bpy.data.meshes.new("car");me.from_pydata(v,[],f);ul=me.uv_layers.new();me.update()
        for l in me.loops: q=v[l.vertex_index];ul.data[l.index].uv=(q[0]/Wm+.5,q[2]/Hm)
        m=bpy.data.materials.new("car");m.use_nodes=True;t=m.node_tree;b=t.nodes["Principled BSDF"];ti=t.nodes.new("ShaderNodeTexImage");ti.image=im;t.links.new(ti.outputs[0],b.inputs["Base Color"]);t.links.new(ti.outputs[1],b.inputs["Alpha"]);t.links.new(ti.outputs[0],b.inputs["Emission Color"]);b.inputs["Emission Strength"].default_value=.10;b.inputs["Roughness"].default_value=.42;b.inputs["Coat Weight"].default_value=.25
        o=obj(me,m)
        for fr in range(-1,nf+1): o.location=(0,ry(fr),.02+.05*math.exp(-max(0,fr-N0)/7)*math.sin(max(0,fr-N0)*.9)*(fr>N0));o.keyframe_insert("location",frame=fr)
    if SC:
        for o in sta+[fl]: o.is_shadow_catcher=True
        me=bpy.data.meshes.new('sky');me.from_pydata([(-6,6.5,-.2),(6,6.5,-.2),(6,6.5,6),(-6,6.5,6)],[],[(0,1,2,3)]);me.update();sk=obj(me,skymat(),0,False);sk.visible_shadow=False
    # 걸린 액자, 선반
    wd=mat("wd",(.20,.11,.055),.55,0,0,.2);pa=mat("pa",(.72,.66,.52),.8,0,0,.1);gr=mat("gr",(.22,.32,.30),.5)
    def bar(a,b,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=[(p+q)/2 for p,q in zip(a,b)]);o=bpy.context.object;o.scale=[abs(p-q) for p,q in zip(a,b)];o.data.materials.append(m);bpy.ops.object.transform_apply(location=False,scale=True);d=o.modifiers.new("b","BEVEL");d.width=.006;d.segments=3;return o
    fr_=[] if SC else [bar((-.36,-.10,1.78),(.36,-.06,2.34),wd),bar((-.31,-.108,1.83),(.31,-.09,2.29),pa),bar((-.20,-.112,1.93),(.20,-.10,2.08),gr)];piv=bpy.data.objects.new("p",None);col.objects.link(piv);piv.location=(.0,-.08,2.40)
    for o in fr_: o.parent=piv;o.matrix_parent_inverse=piv.matrix_world.inverted() if False else __import__("mathutils").Matrix.Translation((0,.08,-2.40))
    for f in range(0,nf+1): u=max(0,f-N0)/24;piv.rotation_euler=(0,rad(24)*(1-math.exp(-7*u))+rad(20)*math.exp(-2.1*u)*math.sin(u*9.5),0);piv.keyframe_insert("rotation_euler",frame=f)
    for s in(() if SC else (-1,1)):
        for z in(1.15,1.75): bar((s*1.55,-.36,z),(s*2.6,-.02,z+.04),wd)
        for k in range(9):
            z=(1.19,1.79)[k%2];r=R.uniform(.05,.09);h=R.uniform(.13,.26);bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=(s*(1.66+.18*(k//2)+R.uniform(-.02,.02)),-.19,z+h/2));o=bpy.context.object;o.data.materials.append(mat("can",R.choice([(.55,.10,.06),(.62,.48,.16),(.12,.22,.30),(.45,.44,.40),(.20,.30,.20)]),R.uniform(.3,.5),R.choice([0,.6]),0,.1));bpy.ops.object.shade_smooth_by_angle(angle=rad(35));d=o.modifiers.new("b","BEVEL");d.width=.006;d.segments=3
    def area(loc,to,sz,pw,cl):
        L=bpy.data.lights.new("a","AREA");L.size=sz;L.energy=pw;L.color=cl;o=bpy.data.objects.new("a",L);col.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    area((-3.6,-4.2,4.6),(0,0,1.1),1.6,420,(1,.90,.74));area((3.4,-5,2.4),(0,0,1),2.5,70,(.7,.82,1));area((0,3.6,3.0),(0,0,.9),2.4,900,(1,.95,.85))
    C=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",C);col.objects.link(cam);S.camera=cam;C.lens=40;C.sensor_fit="VERTICAL";C.sensor_height=36
    for f in range(0,nf+1):
        u=max(0,f-N0);sh=0 if SC else .05*math.exp(-u/5)*(f>=N0);cam.location=((0 if SC else .10)+sh*math.sin(f*2.1),-5.0+(0 if SC else .25*f/nf),1.08+sh*math.cos(f*2.7));cam.rotation_euler=(Vector((0,0,1.22+sh*.6*math.sin(f*3.3)))-cam.location).to_track_quat("-Z","Y").to_euler();cam.keyframe_insert("location",frame=f);cam.keyframe_insert("rotation_euler",frame=f)
    return S
if __name__=="__main__":
    a=sys.argv[1:];nf=int(a[4]) if len(a)>4 else 64;S=build(nf);setup(S,int(a[2]) if len(a)>2 else 100,int(a[3]) if len(a)>3 else 48);S.render.film_transparent=SC;os.makedirs(a[0],exist_ok=True)
    bpy.ops.ptcache.bake_all(bake=True);S.render.use_motion_blur=True;S.render.motion_blur_shutter=.35
    s=a[1];F=[int(x) for x in s.split(",")] if "-" not in s else list(range(int(s.split("-")[0]),int(s.split("-")[1].split(":")[0])+1,int(s.split(":")[1]) if ":" in s else 1))
    for f in range(0,max(F)+1):
        S.frame_set(f)
        if f in F and not os.path.exists(f"{a[0]}/{f:04d}.png"): 
            if SC:   # 물건이 덮은 자리만(그림자 빼고) 따로
                C=[o for o in bpy.data.objects if o.is_shadow_catcher];q=S.cycles;k=(q.samples,q.max_bounces,q.use_denoising)
                for o in C:o.is_shadow_catcher=False;o.is_holdout=True
                q.samples,q.max_bounces,q.use_denoising=20,0,False;S.render.filepath=f"{a[0]}/m{f:04d}.png";bpy.ops.render.render(write_still=True);q.samples,q.max_bounces,q.use_denoising=k
                for o in C:o.is_shadow_catcher=True;o.is_holdout=False
            S.render.filepath=f"{a[0]}/{f:04d}.png";bpy.ops.render.render(write_still=True)
