"""사진과 같은 하늘·바닥·차 색으로 맞춘 3D 원리 장면. python mix3d.py 폴더 WxH spp 장면 시작 끝 [건너뛰기]"""
import sys,os,time,warnings;warnings.filterwarnings("ignore")
MX=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","ep06","render"))
import ep8_scenes as Z;from ep8_scenes import *
MX=os.path.dirname(os.path.abspath(__file__))
def tex(name,path,em=0.,scale=(1,1),rough=.9,bump=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n["Principled BSDF"];i=n.new("ShaderNodeTexImage");i.image=bpy.data.images.load(path);i.extension="MIRROR";tc=n.new("ShaderNodeTexCoord");mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(*scale,1);l.new(tc.outputs["UV"],mp.inputs[0]);l.new(mp.outputs[0],i.inputs[0])
    if em: e=n.new("ShaderNodeEmission");e.inputs[1].default_value=em;l.new(i.outputs[0],e.inputs[0]);l.new(e.outputs[0],[x for x in n if x.type=="OUTPUT_MATERIAL"][0].inputs[0])
    else:
        l.new(i.outputs[0],p.inputs["Base Color"]);p.inputs["Roughness"].default_value=rough
        if bump: b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=bump;b.inputs["Distance"].default_value=.01;l.new(i.outputs[0],b.inputs["Height"]);l.new(b.outputs[0],p.inputs["Normal"])
    return m
def quad(name,V_,mt):
    o=K.mesh(name,V_,[(0,1,2,3)],mt,smooth=False);me=o.data;uv=me.uv_layers.new(name="u")
    for j,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[j].uv=c
    return o
def outdoor(m,look="",k=1.,x=0.):
    s=bpy.context.scene;s.view_settings.view_transform="Standard";s.view_settings.look="None";s.view_settings.exposure=0.
    w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.80,.84,.90,1);b.inputs[1].default_value=.46
    L=C.light("SUN",(-4,-5,8),2.6,(1.,.97,.93),.45,(0,0,0))
    D=75;bw=5414/1000*0+150;bh=bw*BACK[0]/BACK[1];o=quad("하늘판",[(-bw/2,D,0),(bw/2,D,0),(bw/2,D,bh),(-bw/2,D,bh)],tex("하늘",MX+"/back.png",em=1.));o.visible_shadow=False;o.visible_diffuse=False
    quad("바닥",[(-75,-20,0),(75,-20,0),(75,D,0),(-75,D,0)],tex("아스팔트",MX+"/asph.png",scale=(75,47),rough=.88,bump=.5))
    ln=C.mat("흰줄",(.56,.56,.54),.9,var=.35,bump=.4,bscale=60);box((0,3.4,.003),(150,.13,.004),ln,bv=0);box((2.7,0,.003),(.13,12,.004),ln,(0,0,.16),0);box((0,-2.1,.003),(150,.13,.004),ln,bv=0)
BACK=(950,5412)
def recol(m):
    """차·인형·기둥을 사진과 같은 색과 재질로"""
    def c(k,col,r=None,coat=None,bump=None):
        n=m[k].node_tree;p=n.nodes["Principled BSDF"]
        rm=[l for l in n.links if l.to_socket==p.inputs["Base Color"]]
        for l in rm: 
            src=l.from_node
            for i in src.inputs:
                if i.type=="RGBA" and not i.is_linked: i.default_value=(*[q*(1.06 if i.name=="A" else .88) for q in col],1)
        if not rm: p.inputs["Base Color"].default_value=(*col,1)
        if r is not None: p.inputs["Roughness"].default_value=r
        if coat is not None: p.inputs["Coat Weight"].default_value=coat
    c("teal",(.47,.44,.37),.42,.35);c("roofc",(.56,.53,.46),.42,.35);c("cream",(.02,.02,.022),.35,.4)
    p=m["cutl"].node_tree.nodes["Principled BSDF"];p.inputs["Emission Strength"].default_value=0;c("cutl",(.30,.28,.24),.6)
    p=m["col"].node_tree.nodes["Principled BSDF"];p.inputs["Emission Color"].default_value=(1.,.07,.01,1);p.inputs["Emission Strength"].default_value=.55;c("col",(.85,.07,.015),.4)
    c("dum",(.27,.28,.29),.38,.2)
    for k,col in(("seat",(.33,.32,.29)),("in_car",(.10,.095,.085))):
        if k in m: c(k,col)
    c("wall",(.40,.39,.37),.9);return m
def grunge(mt,amt,sc,st=(1,1,1),lo=.45,hi=.75,bump=.15):
    """때와 닳은 자국: 얼룩을 색에 곱하고 거칠기도 흔든다"""
    n=mt.node_tree.nodes;l=mt.node_tree.links;p=n["Principled BSDF"];b=p.inputs["Base Color"];tc=n.new("ShaderNodeTexCoord");mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=st;l.new(tc.outputs["Object"],mp.inputs[0]);t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=sc;t.inputs["Detail"].default_value=12;t.inputs["Roughness"].default_value=.72;l.new(mp.outputs[0],t.inputs[0]);r=n.new("ShaderNodeMapRange");r.inputs[1].default_value=lo;r.inputs[2].default_value=hi;r.inputs[3].default_value=1.;r.inputs[4].default_value=1-amt;l.new(t.outputs[0],r.inputs[0])
    m=n.new("ShaderNodeVectorMath");m.operation="SCALE"
    if b.is_linked: l.new(b.links[0].from_socket,m.inputs[0])
    else: m.inputs[0].default_value=tuple(b.default_value)[:3]
    l.new(r.outputs[0],m.inputs["Scale"]);l.new(m.outputs[0],b);bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=bump;bp.inputs["Distance"].default_value=.004;l.new(t.outputs[0],bp.inputs["Height"]);l.new(bp.outputs[0],p.inputs["Normal"])
def conc(mt):
    n=mt.node_tree.nodes;l=mt.node_tree.links;p=n["Principled BSDF"];i=n.new("ShaderNodeTexImage");i.image=bpy.data.images.load(MX+"/conc.png");i.projection="BOX";i.projection_blend=.1;i.extension="MIRROR";tc=n.new("ShaderNodeTexCoord");mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(.9,.9,.55);l.new(tc.outputs["Object"],mp.inputs[0]);l.new(mp.outputs[0],i.inputs[0]);l.new(i.outputs[0],p.inputs["Base Color"])
_rc=recol
def recol(m):
    _rc(m);conc(m["wall"])
    for k,a,sc,st in(("teal",.45,3.2,(1,1,2.2)),("roofc",.35,4,(1,1,1)),("dum",.40,14,(1,1,1)),("cutl",.5,9,(1,1,1)),("engine",.6,8,(1,1,1)),("rim",.4,9,(1,1,1)),("blk",.45,7,(1,1,1))):
        if k in m: grunge(m[k],a,sc,st)
    for x in bpy.data.materials:
        if x.name.split(".")[0] in("좌석","차속"): grunge(x,.45,9,(1,1,1))
    return m
_bar=Z.barrier
def bar_(m,x,h=1.75,**k):
    _bar(m,x,2.6,**k);[setattr(o,"hide_render",True) for o in bpy.data.objects if o.name.startswith("빗금")]
Z.barrier=bar_
_m=Z.mats8;_st=Z.st
def st(exp=0.): return recol(_st(exp))
Z.st=st;Z.room8=outdoor
if __name__=="__main__":
    o,sz,sp,sc,a,b=sys.argv[1:7];W,H=map(int,sz.split("x"));step=int(sys.argv[7]) if len(sys.argv)>7 else 1;os.makedirs(o,exist_ok=True)
    F0={"s_slow":63,"s_ghost":215}[sc];OFF={"s_slow":0.,"s_ghost":.55}[sc];N={"s_slow":114,"s_ghost":48}[sc];t=time.time();fn=getattr(Z,sc)()
    if "-names" in os.environ.get("DBG",""): print(sorted({x.name.split(".")[0] for x in bpy.data.materials}))
    print("짓기",round(time.time()-t,1),flush=True)
    for f in range(int(a),int(b),step):
        p=f"{o}/{F0+f:05d}.png"
        if os.path.exists(p): continue
        t=time.time();q=f/24+OFF;fn(f/(N-1),q);C.render(p[:-4]+"_w.png",(W,H),int(sp));os.replace(p[:-4]+"_w.png",p);print(f,round(time.time()-t,1),flush=True)
