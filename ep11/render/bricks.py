"""떨어지는 벽돌 조각 그림 12장(투명 바탕). python bricks.py 나갈폴더"""
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Euler
from wall import brickmat,boxmesh,CX,R
from dial import mat,setup
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;W.node_tree.nodes["Background"].inputs[0].default_value=(.6,.72,.95,1);W.node_tree.nodes["Background"].inputs[1].default_value=.6
br=brickmat();mo=mat("mo",(.27,.24,.21),.95,0,0,.6);L=bpy.data.lights.new("s","SUN");L.energy=3.2;L.color=(1,.94,.82);o=bpy.data.objects.new("s",L);bpy.context.collection.objects.link(o);o.rotation_euler=(.7,-.5,0)
C=bpy.data.cameras.new("c");c=bpy.data.objects.new("c",C);bpy.context.collection.objects.link(c);S.camera=c;C.lens=85;c.location=(0,-.95,0);c.rotation_euler=(math.pi/2,0,0);setup(S,100,32);S.render.resolution_x=S.render.resolution_y=256;os.makedirs(sys.argv[1],exist_ok=True)
for i in range(12):
    o=bpy.data.objects.new("b",boxmesh(f"b{i}",CX if i%3 else CX/2,(br,mo),.007));bpy.context.collection.objects.link(o);o.rotation_euler=Euler([R.uniform(0,6.28) for _ in range(3)]);d=o.modifiers.new("b","BEVEL");d.width=.007;d.segments=2;S.render.filepath=f"{sys.argv[1]}/b{i}.png";bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o)
