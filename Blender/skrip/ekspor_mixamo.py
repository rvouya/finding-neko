"""Tokoh -> lengan diiris lepas dari jaket -> pose A 45 derajat -> tokoh_apose.blend (detail penuh) + tokoh_mixamo_a.fbx (ringan, untuk auto-rigger)."""
import bpy,os,math,bmesh,numpy as np; from mathutils import Matrix,Vector; from mathutils.kdtree import KDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M=os.path.join(R,"assets","model")
bpy.ops.wm.open_mainfile(filepath=os.path.join(M,"karakter.blend")); o=bpy.data.objects["tokoh"]; o.modifiers.clear(); o.vertex_groups.clear()
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x,do_unlink=True)
s=bpy.context.scene; bpy.context.view_layer.objects.active=o; o.select_set(True); me=o.data; mt=me.materials[0]
smooth=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); garis=lambda z:.115+.23*(.93-z); KETIAK=.835
# simpan warna/UV/bobot proyeksi per titik
n=len(me.vertices); A=np.array([v.co for v in me.vertices]); li=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",li); at={}
for u in me.uv_layers: q=np.empty(len(li)*2); u.data.foreach_get("uv",q); z=np.zeros((n,2)); z[li]=q.reshape(-1,2); at[u.name]=z
c=np.empty(n*4); me.attributes["isi"].data.foreach_get("color",c); at["isi"]=c.reshape(-1,4)
for k in ("w0","w1"): q=np.empty(n); me.attributes[k].data.foreach_get("value",q); at[k]=q
kd=KDTree(n); [kd.insert(p,i) for i,p in enumerate(A)]; kd.balance()
# pisau: lempeng 7 mm pada garis badan-lengan, dari ketiak ke bawah
bm=bmesh.new()
for sg in (1,-1):
    V=[bm.verts.new((x,sg*(garis(z)+d),z)) for x in (-.25,.09 if sg>0 else .25) for z in (.40,KETIAK) for d in (-.0035,.0035)]
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([V[i] for i in f])
V=[bm.verts.new((x,y,z)) for x in (.086,.093) for z in (.40,KETIAK) for y in (.13,.4)]   # bilah depan kiri: lengan vs tas
for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([V[i] for i in f])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); k=bpy.data.meshes.new("pisau"); bm.to_mesh(k); ko=bpy.data.objects.new("pisau",k); s.collection.objects.link(ko)
m=o.modifiers.new("b","BOOLEAN"); m.object=ko; m.operation="DIFFERENCE"; m.solver="EXACT"; m.use_self=True; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(ko,do_unlink=True)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.03],cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
seen=set(); kecil=[]   # serpihan sisa irisan
for v0 in bm.verts:
    if v0 in seen: continue
    st=[v0]; seen.add(v0); isl=[]
    while st:
        v=st.pop(); isl.append(v)
        for e in v.link_edges:
            u=e.other_vert(v)
            if u not in seen: seen.add(u); st.append(u)
    if len(isl)<600: kecil+=isl
bmesh.ops.delete(bm,geom=kecil,context="VERTS"); print("UKUR serpihan",len(kecil))
print("UKUR titik",n,"->",len(bm.verts),"tepi terbuka",sum(len(e.link_faces)==1 for e in bm.edges)); bm.to_mesh(me); bm.free()
for f in me.polygons: f.use_smooth=True; f.material_index=0
P=np.array([v.co for v in me.vertices]); H=[kd.find_n(p,3) for p in P]; I=np.array([[h[1] for h in j] for j in H]); W=1/np.maximum([[h[2] for h in j] for j in H],1e-6); W/=W.sum(1,keepdims=True); mix=lambda a:(a[I]*(W[...,None] if a.ndim>1 else W)).sum(1).astype(np.float32)
li=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",li)
for k in ("p0","p1"): me.uv_layers[k].data.foreach_set("uv",mix(at[k])[li].ravel())
# sisi kiri jaket kena warna tas: pakai warna sisi kanan (cermin)
isi=mix(at["isi"]); w0,w1=mix(at["w0"]),mix(at["w1"]); q=np.nonzero((P[:,1]>.1)&(P[:,0]<.089)&(P[:,2]>.535)&(P[:,2]<.84)&(P[:,1]<garis(P[:,2])+.045))[0]
for i in q: isi[i]=at["isi"][kd.find((P[i,0],-P[i,1],P[i,2]))[1]]
w0[q]=0; w1[q]=0
me.attributes["isi"].data.foreach_set("color",isi.ravel()); [me.attributes[k].data.foreach_set("value",v) for k,v in (("w0",w0),("w1",w1))]
# angkat lengan: satu rotasi di poros bahu
x,y,z=P.T; Y=np.abs(y); bl=.004+.03*smooth(z,KETIAK-.01,.93); arm=smooth(Y,garis(z)-bl,garis(z)+bl)*smooth(z,.40,.46)*(1-smooth(z,.985,1.0))*(1-(y>0)*smooth(x,.0885,.0905)*(1-smooth(z,.80,.86)))
for sg in (1,-1):
    h=Vector((0,sg*.145,.9)); T=np.array(Matrix.Translation(h)@Matrix.Rotation(sg*math.radians(45),4,'X')@Matrix.Translation(-h)); q=arm*(np.sign(y)==sg); P=P*(1-q[:,None])+(np.c_[P,np.ones(len(P))]@T.T)[:,:3]*q[:,None]
me.vertices.foreach_set("co",P.astype(np.float32).ravel()); me.update()
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(M,"tokoh_apose.blend"))
# lembar cek
c=bpy.data.objects.new("k",bpy.data.cameras.new("k")); s.collection.objects.link(c); s.camera=c; c.data.type="ORTHO"; c.data.ortho_scale=1.5; s.render.engine="BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples=8; s.view_settings.view_transform="Standard"; s.render.resolution_x=s.render.resolution_y=700; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.85,.9,1); l=bpy.data.objects.new("l",bpy.data.lights.new("l","SUN")); s.collection.objects.link(l); l.data.energy=2; l.rotation_euler=(.6,.4,.8)
for k,(an,zz) in enumerate(((0,.7),(55,-.6),(150,.2))): q=math.radians(an); c.location=(4*math.cos(q),4*math.sin(q),zz); c.rotation_euler=(Vector((0,0,.7))-c.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(R,"renders",f"apose_{k}.png"); bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(c,do_unlink=True); bpy.data.objects.remove(l,do_unlink=True)
d=o.modifiers.new("d","DECIMATE"); d.ratio=.16; bpy.ops.object.modifier_apply(modifier="d"); me.materials.clear()
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
o.rotation_euler[2]=-math.pi/2; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
f=os.path.join(M,"tokoh_mixamo_a.fbx"); bpy.ops.export_scene.fbx(filepath=f,use_selection=True,object_types={"MESH"},add_leaf_bones=False,bake_anim=False); print("UKUR ringan",len(me.vertices),os.path.getsize(f)//1024,"KB",[round(v,2) for v in o.dimensions])
