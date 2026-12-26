"""멀리서 본 기차(wide)와 지붕 위를 달리는 사람 8동작(run). python run3d.py wide|run"""
import sys,math;k=sys.argv[1]
src=open("base2.py").read();src=src.split("RZ=1.1+H+.49;x=")[0].replace("kind,out=sys.argv[1:3];part=sys.argv[3] if len(sys.argv)>3 else \"all\"","kind,out,part='side','','x'")
exec(src)
RZ=1.1+H+.49
def light():
    w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.62,.68,.75,1);w.node_tree.nodes["Background"].inputs[1].default_value=.9
    s=bpy.data.lights.new("s","SUN");s.energy=2.2;s.angle=.35;so=bpy.data.objects.new("s",s);so.rotation_euler=(math.radians(52),math.radians(12),math.radians(-28));sc.collection.objects.link(so)
c=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",c);sc.collection.objects.link(co);sc.camera=co;c.type="ORTHO";co.rotation_euler=(math.radians(84),0,0);light()
sc.render.engine="CYCLES";sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA";sc.view_settings.view_transform="AgX"
if k=="wide":
    for i in(-1,0,1): car(-L/2+i*(L+GAP))
    c.ortho_scale=2*(L+GAP);co.location=(0,-40,2.55+4.2);sc.render.resolution_x,sc.render.resolution_y=1344,448;sc.render.filepath="g/wide.png";bpy.ops.render.render(write_still=True)
else:
    keep=set(bpy.data.objects);c.ortho_scale=2.6;co.location=(0,-20,1.05+2.1);sc.render.resolution_x=sc.render.resolution_y=640
    def leg(o,th,kn,m1):  # th: 앞으로 든 각, kn: 무릎 굽힘
        a=V((math.sin(th),0,-math.cos(th)))*.45;p=V(o)+a;b=V((math.sin(th-kn),0,-math.cos(th-kn)))*.46;q=p+b;cap(o,p,.092,TR,.072);cap(p,q,.07,TR,.052);f=V((math.cos(th-kn),0,math.sin(th-kn)))*.17;cap(q,q+f,.052,BT,.045);return q.z
    def arm(o,th,el): a=V((math.sin(th),0,-math.cos(th)))*.30;p=V(o)+a;b=V((math.sin(th+el),0,-math.cos(th+el)))*.28;q=p+b;cap(o,p,.062,CO,.054);cap(p,q,.054,CO,.045);cap(q,q+b*.18,.042,SK,.035)
    for n in range(8):
        for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o,do_unlink=True)
        t=n/8*2*math.pi;z=.93+.05*abs(math.sin(t+.4));zs=[]
        for s in(0,math.pi): u=t+s;zs.append(leg((0,-.1 if s else .1,z),.12+.72*math.sin(u),.35+.85*max(0,math.cos(u+.35))+.15,TR))
        cap((0,0,z),(.13,0,z+.50),.165,CO,.185);cap((0,0,z-.02),(-.10-.04*math.sin(2*t),0,z-.34),.185,CO,.235);cap((.16,0,z+.62),(.18,0,z+.70),.06,SK)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.112,location=(.21,0,z+.80));bpy.context.object.data.materials.append(SK);cap((.185,0,z+.875),(.20,0,z+.905),.118,CO,.105)
        for s,y in((math.pi,-.21),(0,.21)): u=t+(0 if y<0 else math.pi)+math.pi*(1);arm((.11,y,z+.46),.10+.75*math.sin(u if y<0 else u),1.25)
        sc.render.filepath=f"g/R{n}.png";bpy.ops.render.render(write_still=True)
