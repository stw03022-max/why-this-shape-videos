exec(open("doll.py").read().split('if __name__=="__main__"')[0])
reset();sun(2.6,40,-25,.4,(.95,.97,1));P=pad(1,"yel");P.scale.x=1.2;neck("yel");strap(1.08,.21,.17,.03);strap(1.27,.21,.17,.03)
pose(0,6,0);root.matrix_world=root.matrix_world@X.Rotation(R(0),4,"Z");camera((-.9,-1.55,2.1),(-.10,0,.05),60);sc.cycles.samples=32
sc.render.resolution_x=sc.render.resolution_y=900;sc.camera.data.sensor_fit="AUTO";sc.render.filepath="d/vest0.png";bpy.ops.render.render(write_still=True)
