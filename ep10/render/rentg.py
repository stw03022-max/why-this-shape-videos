exec(open("doll.py").read().split('if __name__=="__main__"')[0])
reset();sun(3.0,50,-22);M["blu"]=mat("blu",(.02,.12,.55),.6,bump=.3,sc=30);M["ir"]=mat("ir",(.4,.4,.42),.3)
cols=["org","yel","red","blu"]
def vest(px,pz,m,yaw):
    e=bpy.data.objects.new("e",None);sc.collection.objects.link(e);global root;old=root;root=e
    shell(m);p=pad(1,m);p.scale.x=.9;pad(-1,m);strap(1.07,.195,.200,.035);strap(1.20,.195,.200,.035);cap((0,-.17,1.44),(0,.17,1.44),.010);fin(bpy.context.object,"bk",root);cap((0,0,1.44),(0,0,1.56),.007);fin(bpy.context.object,"bk",root)
    e.matrix_world=X.Translation((0,px,pz))@X.Rotation(R(yaw),4,"Z");root=old
import random;random.seed(3);k=0
for r,z in enumerate((.62,-.08,-.78)):
    c=cap((-.02,-2.4,z+.42),(-.02,2.4,z+.42),.016);fin(bpy.context.object,"ir",root,(0,0,0))
    for i in range(9): vest(-1.92+i*.48+(.0 if r%2 else .12),z,cols[(i*3+r*2+(i//4))%4],random.uniform(-16,16));k+=1
camera((7.2,0,.05),(0,0,-.05),70);sc.render.resolution_x,sc.render.resolution_y=1344,1216;sc.camera.data.sensor_fit="VERTICAL";sc.render.filepath="g/rent.png";bpy.ops.render.render(write_still=True)
