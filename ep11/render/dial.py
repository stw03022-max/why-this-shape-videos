"""운전대 기둥의 옛 기어 글자판. build(글자, 바늘자리, 켤글자들) → 투명 바탕으로 굽는다. 회사 표시는 없음
python dial.py 나갈파일.png 글자들(PNDLR) 바늘(0~4, 소수 가능) 켤글자(LR 등, -는 없음) [크기%] [샘플]"""
import bpy,math,sys
from mathutils import Vector
rad=math.radians
def mat(n,c,r=.4,m=0.,e=0.,bump=0.,coat=0.):
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;b=t.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m
    if e: b.inputs["Emission Color"].default_value=(*c,1);b.inputs["Emission Strength"].default_value=e
    if coat: b.inputs["Coat Weight"].default_value=coat;b.inputs["Coat Roughness"].default_value=.06
    z=t.nodes.new("ShaderNodeTexNoise");z.inputs["Scale"].default_value=9;z.inputs["Detail"].default_value=8;k=t.nodes.new("ShaderNodeMapRange");k.inputs[1].default_value=.35;k.inputs[2].default_value=.7;k.inputs[3].default_value=max(.03,r*.7);k.inputs[4].default_value=min(1,r*1.5);t.links.new(z.outputs[0],k.inputs[0]);t.links.new(k.outputs[0],b.inputs["Roughness"])
    if bump: q=t.nodes.new("ShaderNodeBump");q.inputs["Strength"].default_value=bump;z2=t.nodes.new("ShaderNodeTexNoise");z2.inputs["Scale"].default_value=160;t.links.new(z2.outputs[0],q.inputs["Height"]);t.links.new(q.outputs[0],b.inputs["Normal"])
    return M
def obj(me,m,bev=0,sm=True):
    o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
    if bev: d=o.modifiers.new("b","BEVEL");d.width=bev;d.segments=4;d.limit_method="ANGLE"
    if sm: [setattr(p,"use_smooth",True) for p in me.polygons];
    return o
def fan(r0,r1,a0,a1,y0,y1,m,bev=.02,n=64,sm=True):
    """부채꼴 판"""
    v=[];f=[]
    for i in range(n+1):
        a=rad(a0+(a1-a0)*i/n);c,s=math.cos(a),math.sin(a);v+=[(r0*c,y0,r0*s),(r1*c,y0,r1*s),(r1*c,y1,r1*s),(r0*c,y1,r0*s)]
    for i in range(n): p=i*4;q=p+4;f+=[(p,p+1,q+1,q),(p+1,p+2,q+2,q+1),(p+2,p+3,q+3,q+2),(p+3,p,q,q+3)]
    f+=[(0,3,2,1),(n*4,n*4+1,n*4+2,n*4+3)];me=bpy.data.meshes.new("fan");me.from_pydata(v,[],f);me.update();o=obj(me,m,bev,False);o.modifiers.new("w","WEIGHTED_NORMAL");[setattr(p,"use_smooth",True) for p in me.polygons];return o
def cyl(r,y0,y1,m,x=0,z=0,bev=.02,n=96,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=abs(y1-y0),location=(x,(y0+y1)/2,z),rotation=(rad(-90),0,0));o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth_by_angle(angle=rad(35))
    if bev: d=o.modifiers.new("b","BEVEL");d.width=bev;d.segments=4;d.limit_method="ANGLE"
    return o
def rod(p,q,r,m):
    p,q=Vector(p),Vector(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d.length,location=(p+q)/2);o=bpy.context.object;o.rotation_mode="QUATERNION";o.rotation_quaternion=d.to_track_quat("Z","Y");o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
ANG=lambda i:126-18*i            # 글자 자리(도)
LEV=lambda i:-4-12*i             # 레버 각도(도)
def build(word="PNDLR",pos=3.,lit="",wheel=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes["Background"];tc=nt.nodes.new("ShaderNodeTexCoord");sp=nt.nodes.new("ShaderNodeSeparateXYZ");cr=nt.nodes.new("ShaderNodeValToRGB");nt.links.new(tc.outputs["Generated"],sp.inputs[0]);mr=nt.nodes.new("ShaderNodeMapRange");mr.inputs[1].default_value=-1;nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.36;e[0].color=(.05,.045,.04,1);e[1].position=.60;e[1].color=(.62,.72,.85,1);q=e.new(.47);q.color=(.20,.17,.14,1);nt.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.55
    chrome=mat("chrome",(.86,.86,.85),.10,1.);ivory=mat("ivory",(.80,.74,.60),.30,0,0,.02,.6);green=mat("green",(.16,.30,.25),.32,0,0,.03,.7);face=mat("face",(.030,.034,.038),.35,0,0,.02,.4);red=mat("red",(.85,.03,.02),.28,0,.35,0,.5);off=mat("off",(.90,.86,.74),.5,0,.25);on=mat("on",(1.,.62,.10),.5,0,3.2);on2=mat("on2",(.10,.95,.35),.5,0,2.2);back=mat("rim",(.10,.12,.12),.5)
    fan(.58,1.34,146,34,-.02,.16,chrome,.05);fan(.66,1.26,143,37,-.07,.02,face,.012);fan(.655,.685,143,37,-.085,-.05,chrome,.006);fan(1.235,1.265,143,37,-.085,-.05,chrome,.006)
    F=bpy.data.fonts.load("/home/user/why-this-shape-videos/ep11/render/NanumSquareB.ttf")
    for i,c in enumerate(word):
        a=rad(ANG(i));r=1.04;t=bpy.data.curves.new("t","FONT");t.body=c;t.font=F;t.size=.30;t.align_x="CENTER";t.align_y="CENTER";t.extrude=.012;t.bevel_depth=.003;o=bpy.data.objects.new("t",t);bpy.context.collection.objects.link(o);o.location=(r*math.cos(a),-.085,r*math.sin(a));o.rotation_euler=(rad(90),a-rad(90) and -(a-rad(90)),0);o.data.materials.append((on2 if c=="L" else on) if c in lit else off)
        rod((.80*math.cos(a),-.078,.80*math.sin(a)),(.87*math.cos(a),-.078,.87*math.sin(a)),.011,(on2 if c=="L" else on) if c in lit else off)
    a=rad(ANG(pos));c,s=math.cos(a),math.sin(a);n=(-s,c);me=bpy.data.meshes.new("nd");w0,w1=.034,.010;P=[(.30*c+n[0]*w0,.30*s+n[1]*w0),(.30*c-n[0]*w0,.30*s-n[1]*w0),(.90*c-n[0]*w1,.90*s-n[1]*w1),(.90*c+n[0]*w1,.90*s+n[1]*w1)];me.from_pydata([(x,-.15,z) for x,z in P]+[(x,-.125,z) for x,z in P],[],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);me.update();obj(me,red,.005,False)
    cyl(.60,.0,1.2,green,bev=.05);cyl(.50,-.20,.05,chrome,bev=.05);cyl(.43,-.27,-.15,ivory,bev=.07);cyl(.16,-.33,-.25,chrome,bev=.03)
    l=rad(LEV(pos));d=(math.cos(l),math.sin(l));A=(.45*d[0],-.06,.45*d[1]);B=(1.02*d[0],-.34,1.02*d[1]);rod(A,B,.050,chrome)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.135,location=(1.08*d[0],-.37,1.08*d[1]));o=bpy.context.object;o.scale=(1,1,1);o.data.materials.append(ivory);bpy.ops.object.shade_smooth();bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.022,location=(.985*d[0],-.325,.985*d[1]));o=bpy.context.object;o.rotation_mode="QUATERNION";o.rotation_quaternion=(Vector(B)-Vector(A)).to_track_quat("Z","Y");o.data.materials.append(chrome);bpy.ops.object.shade_smooth()
    if wheel:
        bpy.ops.mesh.primitive_torus_add(major_radius=2.15,minor_radius=.085,major_segments=160,minor_segments=32,location=(0,-.55,-.05),rotation=(rad(90),0,0));o=bpy.context.object;o.data.materials.append(ivory);bpy.ops.object.shade_smooth()
    def area(loc,sz,pw,col=(1,1,1)):
        L=bpy.data.lights.new("a","AREA");L.size=sz;L.energy=pw;L.color=col;o=bpy.data.objects.new("a",L);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.2))-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    area((-3.2,-3.4,4.2),2.2,260,(1,.95,.86));area((3.6,-2.2,1.4),1.6,70,(.75,.86,1));area((0,-5,-2.5),3,26,(1,.9,.8))
    C=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",C);bpy.context.collection.objects.link(cam);S.camera=cam;C.lens=62;C.sensor_fit="VERTICAL";C.sensor_height=36;cam.location=(0,-7.6,1.25);cam.rotation_euler=(Vector((0,0,.10))-cam.location).to_track_quat("-Z","Y").to_euler();C.dof.use_dof=True;C.dof.focus_distance=7.6;C.dof.aperture_fstop=1.1
    return S,cam
def setup(S,pct=100,smp=64,thr=4):
    S.render.engine="CYCLES";S.cycles.device="CPU";S.cycles.samples=smp;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03;S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=pct;S.render.film_transparent=True;S.render.image_settings.file_format="PNG";S.render.image_settings.color_mode="RGBA";S.render.threads_mode="FIXED";S.render.threads=thr;S.view_settings.view_transform="AgX";S.view_settings.look="AgX - Medium High Contrast";S.render.use_persistent_data=True
if __name__=="__main__":
    a=sys.argv[1:];S,cam=build(a[1],float(a[2]),a[3]);setup(S,int(a[4]) if len(a)>4 else 100,int(a[5]) if len(a)>5 else 64);S.render.filepath=a[0];bpy.ops.render.render(write_still=True)
