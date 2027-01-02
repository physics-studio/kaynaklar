import os,bpy,bmesh,math,random,sys,json
from mathutils import Vector,Matrix,noise
from bpy_extras.object_utils import world_to_camera_view
random.seed(4)
mode=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,col,rough=0.5,metal=0.0,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.05
    return m
def noisemat(name,c1,c2,scale,rough,bump=0.0):
    m=mat(name,c1,rough); nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=10
    r=nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[1].position=.64
    r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],r.inputs["Fac"]); nt.links.new(r.outputs["Color"],b.inputs["Base Color"])
    if bump:
        bu=nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=bump
        nt.links.new(n.outputs["Fac"],bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"],b.inputs["Normal"])
    return m
red=mat("rail",(0.42,0.055,0.012),0.28,0.35,0.6)
steel=mat("steel",(0.55,0.57,0.6),0.38,0.9)
white=mat("sup",(0.66,0.68,0.7),0.4,0.55,0.2)
conc=noisemat("conc",(0.28,0.27,0.25),(0.4,0.39,0.36),3,0.9,0.3)
grass=noisemat("grass",(0.09,0.16,0.04),(0.19,0.25,0.075),0.35,0.95,0.6)
leaf=noisemat("leaf",(0.015,0.055,0.012),(0.07,0.14,0.025),1.6,0.85,1.0)
trunk=mat("trunk",(0.07,0.04,0.02),0.9)
def obj(name,me,m=None):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o
def tube(pts,rad,m,res=5):
    c=bpy.data.curves.new("c","CURVE"); c.dimensions="3D"; c.bevel_depth=rad; c.bevel_resolution=res; c.use_fill_caps=True
    s=c.splines.new("POLY"); s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts): p.co=(*v,1)
    return obj("t",c,m)
def cyl(a,b,rad,m): return tube([a,b],rad,m,4)
# ---- path (x,z) + depth y
W2=4.3; R=8; rf=6; al=math.radians(70); H=20; xb=-2.94
ze=rf*(1-math.cos(al)); xe=xb-rf*math.sin(al); x0=xe-(H-ze)/math.tan(al)
P=[]
n=90
for i in range(n): t=i/n; P.append((x0+(xe-x0)*t,H+(ze-H)*t,-W2))
for i in range(30):
    a=al*(1-i/30); P.append((xb-rf*math.sin(a),rf*(1-math.cos(a)),-W2))
for i in range(12): P.append((xb+(-xb)*i/12,0,-W2))
ls=len(P)
for i in range(240):
    u=i/240; a=2*math.pi*u; y=-W2+2*W2*(3*u*u-2*u*u*u); P.append((R*math.sin(a),R-R*math.cos(a),y))
le=len(P)
for i in range(61): P.append((11*i/60,0,W2))
base=0.9
pts=[Vector((x,y,z+base)) for x,z,y in P]
def frame(i):
    a=pts[max(0,i-1)]; b=pts[min(len(pts)-1,i+1)]; T=(b-a).normalized()
    N=Vector((-T.z,0,T.x)).normalized(); B=T.cross(N).normalized()
    return T,N,B
F=[frame(i) for i in range(len(pts))]
def off(i,s,d): T,N,B=F[i]; return pts[i]+Vector((0,s,0))+N*d
tube([off(i,-0.65,0) for i in range(len(pts))],0.13,red)
tube([off(i,0.65,0) for i in range(len(pts))],0.13,red)
tube([off(i,0,-0.55) for i in range(len(pts))],0.24,red)
dv=(pts[0]-pts[1]).normalized()
for s_,d_,r_ in ((-0.65,0,0.13),(0.65,0,0.13),(0,-0.55,0.24)):
    tube([off(0,s_,d_),off(0,s_,d_)+dv*3.0],r_,red)
for k_ in (0.9,1.8,2.7):
    for s_ in (-0.65,0.65): cyl(off(0,s_,-0.04)+dv*k_,off(0,0,-0.55)+dv*k_,0.065,steel)
    cyl(off(0,-0.65,-0.06)+dv*k_,off(0,0.65,-0.06)+dv*k_,0.05,steel)
acc=0
for i in range(1,len(pts)):
    acc+=(pts[i]-pts[i-1]).length
    if acc>0.85:
        acc=0
        for s in (-0.65,0.65): cyl(off(i,s,-0.04),off(i,0,-0.55),0.065,steel)
        cyl(off(i,-0.65,-0.06),off(i,0.65,-0.06),0.05,steel)
def pad(x,y): 
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5,depth=0.3,location=(x,y,0.15)); bpy.context.object.data.materials.append(conc)
# ramp supports
last=None
for x in [x0+0.15+k*2.55 for k in range(5)]:
    i=min(range(ls),key=lambda j:abs(pts[j].x-x)); p=off(i,0,-0.75)
    if p.z<1.4: continue
    a=Vector((p.x,p.y-1.1,0)); b=Vector((p.x,p.y+1.1,0))
    for f in (a,b):
        cyl(f,p,0.17,white); pad(f.x,f.y)
    if last:
        h=min(p.z,last.z); z=0.4
        while z+3.2<h:
            for dy in (-0.6,0.6):
                cyl((last.x,last.y+dy,z),(p.x,p.y+dy,z+3.2),0.06,white); cyl((last.x,last.y+dy,z+3.2),(p.x,p.y+dy,z),0.06,white)
                cyl((last.x,last.y+dy,z+3.2),(p.x,p.y+dy,z+3.2),0.07,white)
            z+=3.2
    last=p
# loop supports: outer A frames on the far side
for ang in (55,90,125,235,270,305):
    k=ls+int(240*ang/360); p=off(k,0,-0.8)
    sx=1 if p.x>0 else -1
    f=Vector((p.x+sx*2.6,8.0,0)); cyl(f,p,0.2,white); pad(f.x,f.y)
for k in (ls+int(240*180/360),):
    p=off(k,0,-0.8)
    for sx in (-1,1):
        f=Vector((sx*7.0,9.0,0)); cyl(f,p,0.22,white); pad(f.x,f.y)
for x in (-3.5,3.5,8,10.5):
    i=min(range(len(pts)),key=lambda j:abs(pts[j].x-x)+abs(pts[j].z-base)*5); p=off(i,0,-0.75); cyl((p.x,p.y,0),p,0.14,white)
# ground
def plane(sx,sy,z,m,cx=0,cy=0):
    me=bpy.data.meshes.new("p"); me.from_pydata([(cx-sx,cy-sy,z),(cx+sx,cy-sy,z),(cx+sx,cy+sy,z),(cx-sx,cy+sy,z)],[],[(0,1,2,3)]); return obj("p",me,m)
plane(400,400,0,grass); plane(19,6.5,0.02,conc,-3,1)
# fence
for i in range(-44,45):
    x=i*0.9; cyl((x,-7.5,0),(x,-7.5,1.0),0.04,steel)
for z in (0.55,1.0): cyl((-40,-7.5,z),(40,-7.5,z),0.045,steel)
# trees
bmt=bmesh.new(); bmesh.ops.create_icosphere(bmt,subdivisions=5,radius=1)
for v in bmt.verts:
    v.co*=1+0.32*noise.noise(v.co*2.6)+0.16*noise.noise(v.co*7)
crown=bpy.data.meshes.new("crown"); bmt.to_mesh(crown); bmt.free(); crown.materials.append(leaf)
for k in range(520):
    x=random.uniform(-110,110); y=random.uniform(28,190); s=random.uniform(1.6,3.4)
    cyl((x,y,0),(x,y,s),0.22,trunk)
    for j in range(3):
        o=bpy.data.objects.new("cr",crown); sc.collection.objects.link(o)
        o.location=(x+random.uniform(-1,1),y+random.uniform(-1,1),s+0.8+j*0.9); q=s*random.uniform(.55,.8)*(1-j*0.18); o.scale=(q,q,q*1.05); o.rotation_euler=(random.random(),random.random(),random.random()*6)
# ---- car
paint=mat("paint",(0.012,0.07,0.33),0.16,0.4,1.0); black=mat("blk",(0.012,0.012,0.014),0.45); skin=mat("skin",(0.45,0.22,0.12),0.5); shirt=mat("shirt",(0.65,0.63,0.58),0.7); hair=mat("hair",(0.02,0.012,0.008),0.6)
root=bpy.data.objects.new("car",None); sc.collection.objects.link(root)
def child(o): o.parent=root; return o
def hull(profile,w,m,bev):
    n=len(profile)
    V=[(x,-w/2,z) for x,z in profile]+[(x,w/2,z) for x,z in profile]
    Fc=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new("h"); me.from_pydata(V,[],Fc); o=obj("h",me,m)
    md=o.modifiers.new("b","BEVEL"); md.width=bev; md.segments=4
    for p in me.polygons: p.use_smooth=True
    return child(o)
hull([(-1.55,0.42),(1.35,0.42),(1.85,0.68),(1.75,0.95),(1.0,1.2),(0.75,1.02),(-0.85,1.02),(-1.05,1.55),(-1.5,1.6),(-1.65,0.8)],1.55,paint,0.17)
for s in (-0.79,0.79): child(cyl((-1.45,s,0.72),(1.55,s,0.72),0.045,steel))
for x in (-1.05,1.05):
    for s in (-0.65,0.65):
        child(cyl((x,s-0.13,0.34),(x,s+0.13,0.34),0.3,black)); child(cyl((x,s-0.15,0.34),(x,s+0.15,0.34),0.13,steel))
def ball(loc,r,m,sz=1):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=r); me=bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=obj("s",me,m); o.location=loc; o.scale=(1,1,sz); return child(o)
for x in (-0.55,0.35):
    for s in (-0.36,0.36):
        child(cyl((x,s,0.9),(x+0.04,s,1.45),0.2,shirt)); ball((x+0.07,s,1.76),0.2,skin,1.1); ball((x+0.03,s,1.85),0.2,hair,0.85)
        child(tube([(x,s-0.17,1.4),(x+0.22,s-0.2,1.15),(x+0.45,s-0.14,1.22)],0.06,skin))
        child(tube([(x-0.14,s-0.14,1.62),(x+0.05,s-0.15,1.25),(x+0.2,s,1.05)],0.04,black))
def put(i):
    T,N,B=F[i]; p=pts[i]
    Y=N.cross(T).normalized()
    M=Matrix((T,Y,N)).transposed().to_4x4(); M.translation=p+N*0.06
    root.matrix_world=M @ Matrix.Scale(1.35,4)
if mode=="acilis":
    ci=min(range(ls),key=lambda j:abs((pts[j].z-base)-16))
else: ci=ls+120
put(ci)
# ---- light, sky
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree
bg=nt.nodes["Background"]; tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); r=nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"],sep.inputs[0]); nt.links.new(sep.outputs["Z"],r.inputs["Fac"])
e=r.color_ramp.elements; e[0].position=0.0; e[0].color=(0.72,0.76,0.80,1); e[1].position=0.28; e[1].color=(0.17,0.35,0.68,1)
e2=e.new(0.07); e2.color=(0.48,0.62,0.82,1)
nt.links.new(r.outputs["Color"],bg.inputs["Color"]); bg.inputs["Strength"].default_value=0.75
su=bpy.data.lights.new("sun","SUN"); su.energy=4.2; su.color=(1.0,0.9,0.76); su.angle=math.radians(1.2)
so=obj("sun",su); so.rotation_euler=(math.radians(50),math.radians(-32),0)
# camera
cam=bpy.data.cameras.new("c"); cam.lens=122; cam.sensor_width=36; cam.sensor_fit="HORIZONTAL"
co=obj("cam",cam); tgt=Vector((-2.4,0,9.6)); yaw=math.radians(-17); d=96
co.location=Vector((tgt.x+d*math.sin(yaw),-d*math.cos(yaw),23))
co.rotation_euler=(tgt-co.location).to_track_quat("-Z","Y").to_euler(); sc.camera=co
cam.dof.use_dof=True; cam.dof.focus_distance=(tgt-co.location).length; cam.dof.aperture_fstop=0.35
sc.render.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=pct
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=0.25
bpy.context.view_layer.update()
def proj(v):
    q=world_to_camera_view(sc,co,Vector(v)); return (q.x*1080,(1-q.y)*1920)
car=root.matrix_world
T,N,B=F[ci]
info={"car":proj(car@Vector((0,0,1.0))),"vtip":proj(car@Vector((0,0,1.0))+T*5.5),"mg":proj(car@Vector((0,0,1.0))+Vector((0,0,-5))),
 "top":proj((x0,-1.3,H+base)),"topline":proj((2.5,-1.3,H+base)),"ground":proj((9.5,-1.3,base)),"gtop":proj((9.5,-1.3,H+base)),
 "h16":proj((pts[ci].x,-1.3,16+base)),"h16end":proj((0,-1.3,16+base)),"lb":proj((0,0,base)),"lt":proj((0,0,16+base))}
json.dump(info,open(mode+".json","w"))
sc.render.filepath=os.path.abspath(f"r_{mode}.png")
bpy.ops.render.render(write_still=True)
