import sys,json,math,os,time
exec_src=open('sahne.py').read().split('if mode=="acilis":')[0]
exec_src2=open('sahne.py').read().split('put(ci)\n')[1].split("bpy.context.view_layer.update()\ndef proj")[0]
sys.argv=["x","acilis","100","32"]
exec(exec_src); exec(exec_src2)
from mathutils import Vector,Matrix
plan=json.load(open("plan.json"))
os.makedirs("crops",exist_ok=True)
sc.render.use_persistent_data=True
def col(m,c): m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*c,1)
def setcar(o):
    d=o.get("m",0)
    col(skin,(0.9,0.42,0.02) if d else (0.45,0.22,0.12)); col(shirt,(0.9,0.42,0.02) if d else (0.65,0.63,0.58)); col(hair,(0.9,0.42,0.02) if d else (0.02,0.012,0.008))
    p=Vector((o["p"][0],o["p"][1],o["p"][2]+base)); T=Vector(o["T"]).normalized()
    N=Vector((-T.z,0,T.x)).normalized(); Y=N.cross(T).normalized()
    M=Matrix((T,Y,N)).transposed().to_4x4(); M.translation=p+N*0.06
    root.matrix_world=M @ Matrix.Scale(1.35,4)
    return M
parts=list(root.children_recursive)
def hide(h):
    for c in parts: c.hide_render=h
if not os.path.exists("bg.png"):
    hide(True); sc.cycles.samples=56; sc.render.filepath=os.path.abspath("bg.png"); bpy.ops.render.render(write_still=True); hide(False)
sc.cycles.samples=10
sc.render.use_border=True; sc.render.use_crop_to_border=True
if os.environ.get("SADECE_BG"): sys.exit(0)
part,of=int(os.environ.get("PART",0)),int(os.environ.get("OF",1)); MF=f"meta_{part}.json"
meta=json.load(open(MF)) if os.path.exists(MF) else {}
for n,(k,o) in enumerate(plan["poses"].items()):
    if n%of!=part: continue
    if k in meta and os.path.exists(f"crops/{k}.png"): continue
    setcar(o); bpy.context.view_layer.update()
    M=root.matrix_world
    qs=[world_to_camera_view(sc,co,M@Vector((x,y,z))) for x in (-2.1,2.2) for y in (-1,1) for z in (-0.1,2.2)]
    x0_=max(0,int(min(q.x for q in qs)*1080)-26); x1_=min(1080,int(max(q.x for q in qs)*1080)+26)
    y0_=max(0,int(min(q.y for q in qs)*1920)-26); y1_=min(1920,int(max(q.y for q in qs)*1920)+26)
    if o.get("m") and o["top"]<6:
        x0_=max(0,x0_-130); x1_=min(1080,x1_+130); y0_=max(0,y0_-60); y1_=min(1920,y1_+130)
    r=sc.render; r.border_min_x=x0_/1080; r.border_max_x=x1_/1080; r.border_min_y=y0_/1920; r.border_max_y=y1_/1920
    r.filepath=os.path.abspath(f"crops/{k}.png"); bpy.ops.render.render(write_still=True)
    c=world_to_camera_view(sc,co,M@Vector((0,0,1.0)))
    T=Vector(o["T"]).normalized(); vt=world_to_camera_view(sc,co,M@Vector((0,0,1.0))+T*5.5)
    mg=world_to_camera_view(sc,co,M@Vector((0,0,1.0))+Vector((0,0,-5)))
    trk=world_to_camera_view(sc,co,Vector((o["p"][0],o["p"][1],o["p"][2]+base)))
    px=lambda q:(q.x*1080,(1-q.y)*1920)
    meta[k]={"x":x0_,"ytop":1920-y1_,"car":px(c),"vt":px(vt),"mg":px(mg),"trk":px(trk)}
    json.dump(meta,open(MF,"w"))
    if n%25==0: print("POSE",n,time.strftime("%H:%M:%S"),flush=True)
print("BITTI",flush=True)
