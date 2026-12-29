"""Ruas jalan (x -24..34) -> neko_detektif/Assets/Model/kota.fbx + satu tekstur per jenis benda.
blender -b jalan_jepang_v3.blend -P kota_unity.py [-- hanya,jenis,ini]   (-- : hanya bake jenis itu, FBX tidak ditulis)"""
import bpy,bmesh,os,re,sys,time,json
from mathutils import Vector,Matrix
from math import radians
D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"neko_detektif","Assets","Model"); os.makedirs(D,exist_ok=True)
hanya=sys.argv[sys.argv.index("--")+1].split(",") if "--" in sys.argv else None
X0,X1=-24,34; s=bpy.context.scene; s.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); T0=time.time()
KECIL=("PR_","VM_","SM_"); TANAH={"aspal","garis","putus","zebra","kerb","trotoar","ubin","ubin_bintik","tanah","tanah2","manhole"}; LEWAT=re.compile(r"kabut|air$|fondasi|_imp$|manhole_r|WGT|tokoh|kucing",re.I)
# 1. kumpulkan: jenis -> [matriks]; van dan plang disatukan jadi satu benda
jenis={}; gabung={"van":[],"plang":[],"kabel":[],"jalan":[]}
def akar(o):
    while o.parent: o=o.parent
    return o.name
for i in dg.object_instances:
    o=i.object
    if o.type not in("MESH","CURVE") or not i.show_self: continue
    n=re.sub(r"(_L1)?(\.\d+)?$","",o.name); M=i.matrix_world.copy(); nama=str(o.name)
    if LEWAT.search(n): continue
    B=[M@Vector(c) for c in o.bound_box]; x0,x1=min(b.x for b in B),max(b.x for b in B); y0,y1=min(b.y for b in B),max(b.y for b in B)
    if akar(o)=="VAN_root" or n.startswith("VAN_"): gabung["van"].append((nama,M)); continue
    if n.startswith("plang"): gabung["plang"].append((nama,M)); continue
    if n in TANAH: gabung["jalan"].append((nama,M)); continue
    if n.startswith("gunung"): jenis.setdefault(n,[]).append((nama,M)); continue
    if x1<X0 or x0>X1 or y1<-16.5 or y0>16.5: continue
    if n.startswith("kabel"): gabung["kabel"].append((nama,M)); continue
    if n.startswith(("BGN_","PH_","PR_","VM_","SM_")): jenis.setdefault(n.replace("_mesh",""),[]).append((nama,M))
print("UKUR jenis",{k:len(v) for k,v in jenis.items()},"gabung",{k:len(v) for k,v in gabung.items()})
w=bpy.data.scenes.new("kota"); 
def mesh_dari(n):
    m=bpy.data.meshes.new_from_object(bpy.data.objects[n].evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); return m
src={}
for n,L in jenis.items(): src[n]=mesh_dari(L[0][0])
def satukan(n,L):
    """Gabung banyak benda (koordinat dunia) jadi satu mesh."""
    ob=[]
    for a,M in L:
        m=mesh_dari(a); m.transform(M); 
        if M.determinant()<0: m.flip_normals()
        o=bpy.data.objects.new(n,m); w.collection.objects.link(o); ob.append(o)
    with bpy.context.temp_override(scene=w,view_layer=w.view_layers[0],active_object=ob[0],object=ob[0],selected_objects=ob,selected_editable_objects=ob): bpy.ops.object.join()
    m=ob[0].data; bpy.data.objects.remove(ob[0]); return m
pus={}
for n,L in gabung.items():
    if not L: print("UKUR KOSONG",n); continue
    src[n]=satukan(n,L); pus[n]=Matrix()
    if n in("van","plang"): V=[v.co for v in src[n].vertices]; c=Vector((sum(v.x for v in V)/len(V),sum(v.y for v in V)/len(V),min(v.z for v in V))); src[n].transform(Matrix.Translation(-c)); pus[n]=Matrix.Translation(c)
bpy.context.window.scene=w; w.render.engine="CYCLES"; w.cycles.samples=1; w.cycles.use_denoising=False; P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices(); [setattr(d,"use",d.type!="CPU") for d in P.devices]; w.cycles.device="GPU"
b=w.render.bake; b.use_pass_direct=b.use_pass_indirect=False; b.margin=3; b.use_clear=True
bahan={}; 
def bm_(n): return bahan.setdefault(n,bpy.data.materials.new(n))
def olah(n,m):
    """Bake warna (dan cahaya) ke satu gambar; permukaan kaca jadi slot kedua."""
    t=time.time(); o=bpy.data.objects.new(n,m); w.collection.objects.link(o); vl=w.view_layers[0]; vl.objects.active=o; o.select_set(True)
    kaca={i for i,q in enumerate(m.materials) if q and "kaca" in q.name}
    if n=="van": kaca|={i for i,q in enumerate(m.materials) if q and q.name.lower().startswith(("glass","jendela"))}
    m.uv_layers.active=m.uv_layers.new(name="bake"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=radians(66),margin_method="ADD",island_margin=.0006); bpy.ops.object.mode_set(mode="OBJECT")
    size=1024 if n.startswith(KECIL) or n in("plang",) or n.startswith("gunung") else 2048; nyala=False
    for sl in o.material_slots:
        if not sl.material: sl.material=bm_("kosong"); 
        sl.material=sl.material.copy(); sl.material.use_nodes=True; N=sl.material.node_tree
        for q in N.nodes:
            if q.type=="BSDF_PRINCIPLED": k=q.inputs["Metallic"]; [N.links.remove(l) for l in list(k.links)]; k.default_value=0; nyala|=q.inputs["Emission Strength"].default_value>0 and (max(q.inputs["Emission Color"].default_value[:3])>0 or q.inputs["Emission Color"].is_linked)
            nyala|=q.type=="EMISSION"
    for kind,suf in [("DIFFUSE","_warna")]+([("EMIT","_nyala")] if nyala else []):
        i=bpy.data.images.new(n+suf,size,size)
        for sl in o.material_slots: N=sl.material.node_tree.nodes; x=N.get("tujuan") or N.new("ShaderNodeTexImage"); x.name="tujuan"; x.image=i; N.active=x
        bpy.ops.object.bake(type=kind); i.filepath_raw=os.path.join(D,n+suf+".png"); i.file_format="PNG"; i.save(); bpy.data.images.remove(i)
    idx=[1 if p.material_index in kaca else 0 for p in m.polygons]; m.materials.clear(); m.materials.append(bm_(n)); 
    if kaca: m.materials.append(bm_("kaca"))
    m.polygons.foreach_set("material_index",idx)
    for u in [u.name for u in m.uv_layers if u.name!="bake"]: m.uv_layers.remove(m.uv_layers[u])
    bpy.data.objects.remove(o); print("UKUR",n,"muka",len(m.polygons),"px",size,"nyala",nyala,"kaca",len(kaca),"detik",round(time.time()-t,1),flush=True)
def tanah(m):
    """Potong jalan ke ruas game; UV = meter dunia supaya tekstur aspal bisa diulang di Unity."""
    b=bmesh.new(); b.from_mesh(m)
    for x,arah in ((X0-22,-1),(X1+22,1)): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(x,0,0),plane_no=(arah,0,0),clear_outer=True)
    for y,arah in ((-60,-1),(60,1)): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,y,0),plane_no=(0,arah,0),clear_outer=True)
    b.normal_update(); u=b.loops.layers.uv.active or b.loops.layers.uv.new("bake")
    for f in b.faces:
        for l in f.loops: c=l.vert.co; l[u].uv=(c.x,c.y) if abs(f.normal.z)>.5 else (c.x,c.z) if abs(f.normal.y)>.5 else (c.y,c.z)
    b.to_mesh(m); b.free(); nm=[q.name for q in m.materials]
    for i,q in enumerate(nm): m.materials[i]=bm_("jalan_"+q)   # jangan materials.clear(): nomor bahan tiap muka ikut ter-reset ke 0
    print("UKUR jalan bagian",{q:sum(p.material_index==i for p in m.polygons) for i,q in enumerate(nm)})
    for u in [u.name for u in m.uv_layers if u.name!=m.uv_layers.active.name]: m.uv_layers.remove(m.uv_layers[u])
for n,m in src.items():
    if hanya and n not in hanya: continue
    if n=="jalan": tanah(m)
    elif n=="kabel": m.materials.clear(); m.materials.append(bm_("kabel")); m.polygons.foreach_set("material_index",[0]*len(m.polygons))
    else: olah(n,m)
if not hanya:
    for n,m in src.items():
        for k,(_,M) in enumerate(jenis.get(n) or [(0,pus.get(n,Matrix()))]): o=bpy.data.objects.new(f"{n}__{k}",m); o.matrix_world=M; w.collection.objects.link(o)
    json.dump({o.name:[q.name for q in o.data.materials] for o in w.objects},open(os.path.join(D,"kota.json"),"w"))
    bpy.ops.export_scene.fbx(filepath=os.path.join(D,"kota.fbx"),object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",mesh_smooth_type="FACE",bake_anim=False)
    print("UKUR ekspor",len(w.objects),"benda, muka digambar",sum(len(o.data.polygons) for o in w.objects),"total detik",round(time.time()-T0))
