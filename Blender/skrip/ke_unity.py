"""Bake satu mesh ke satu tekstur lalu ekspor FBX untuk Unity.
blender -b FILE.blend -P ke_unity.py -- NAMA_OBJEK NAMA_KELUAR UKURAN_TEKSTUR [TARGET_MUKA]   (armature + semua aksi ikut kalau ada)"""
import bpy,sys,os,time
from math import radians
nm,out,size=sys.argv[sys.argv.index("--")+1:][:3]; size=int(size); tgt=int((sys.argv[sys.argv.index("--")+1:]+[0])[3] or 0)
D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"neko_detektif","Assets","Model"); t0=time.time()
s=bpy.context.scene; src=bpy.data.objects[nm]; rig=next((m.object for m in src.modifiers if m.type=="ARMATURE"),None)
if rig and not rig.animation_data:   # rig tanpa gerakan (kucing): ekspor diam
    [src.modifiers.remove(m) for m in list(src.modifiers) if m.type=="ARMATURE"]; rig=None
if rig: rig.animation_data.action=None; rig.data.pose_position="REST"
w=bpy.data.scenes.new("bake"); bpy.context.window.scene=w; w.collection.objects.link(src)
if rig: w.collection.objects.link(rig)
src.hide_render=src.hide_viewport=False; src.hide_set(False)
lo=src.copy(); lo.data=src.data.copy(); lo.name=out; w.collection.objects.link(lo); bpy.context.view_layer.objects.active=lo
for o in w.objects: o.select_set(o==lo)
if tgt:
    m=lo.modifiers.new("d","DECIMATE"); m.ratio=tgt/len(lo.data.polygons); bpy.ops.object.modifier_move_to_index(modifier="d",index=0); bpy.ops.object.modifier_apply(modifier="d")
uv=lo.data.uv_layers.new(name="bake"); lo.data.uv_layers.active=uv
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=radians(66),margin_method="ADD",island_margin=.0008); bpy.ops.object.mode_set(mode="OBJECT")
w.render.engine="CYCLES"; w.cycles.samples=4; P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices(); [setattr(d,"use",d.type!="CPU") for d in P.devices]; w.cycles.device="GPU"
b=w.render.bake; b.use_pass_direct=b.use_pass_indirect=False; b.margin=8
def bake(kind,suf):
    """Tiap material diberi node gambar aktif sebagai tujuan bake. Metallic dinolkan agar logam tidak jadi hitam."""
    i=bpy.data.images.new(out+suf,size,size); 
    for sl in lo.material_slots:
        if not sl.material: continue
        n=sl.material.node_tree.nodes; x=n.get("tujuan") or n.new("ShaderNodeTexImage"); x.name="tujuan"; x.image=i; n.active=x
        for q in n:
            if q.type=="BSDF_PRINCIPLED":
                k=q.inputs["Metallic"]; [sl.material.node_tree.links.remove(l) for l in list(k.links)]; k.default_value=0
    bpy.ops.object.bake(type=kind); i.filepath_raw=os.path.join(D,out+suf+".png"); i.file_format="PNG"; i.save(); return i
for sl in lo.material_slots:
    if sl.material: sl.material=sl.material.copy()
bake("DIFFUSE","_warna")
if any(sl.material and any(q.type=="EMISSION" or q.type=="BSDF_PRINCIPLED" and q.inputs["Emission Strength"].default_value>0 for q in sl.material.node_tree.nodes) for sl in lo.material_slots): bake("EMIT","_nyala")
m=bpy.data.materials.new(out); lo.data.materials.clear(); lo.data.materials.append(m)
for u in [u.name for u in lo.data.uv_layers if u.name!="bake"]: lo.data.uv_layers.remove(lo.data.uv_layers[u])
for n in ("M_Walking","M_Sad_Walk","M_Running"):   # buang laju maju: di game perpindahan diatur skrip Pemain
    for c in (bpy.data.actions[n].fcurves if rig and n in bpy.data.actions else ()):
        if c.data_path.endswith('Hips"].location'):
            k=c.keyframe_points; a,b=k[0].co.copy(),k[-1].co.copy(); print("UKUR maju",n,c.array_index,round((b.y-a.y)*rig.matrix_world.to_scale().x,3),"m dalam",round((b.x-a.x)/s.render.fps,3),"detik")
            for q in k: d=(b.y-a.y)*(q.co.x-a.x)/(b.x-a.x); q.co.y-=d; q.handle_left.y-=d; q.handle_right.y-=d
if rig:   # Blender 4.4: "semua aksi" hanya mengisi aksi yang slot-nya terpasang, jadi tiap aksi dijadikan strip NLA dengan slot-nya sendiri
    rig.data.pose_position="POSE"; rig.animation_data.action=None
    for q in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(q)
    for a in bpy.data.actions:
        if a.name.startswith("M_"): q=rig.animation_data.nla_tracks.new(); q.name=a.name; z=q.strips.new(a.name,1,a); z.name=a.name; z.action_slot=a.slots[0]
for o in w.objects: o.select_set(o in (lo,rig))
bpy.ops.export_scene.fbx(filepath=os.path.join(D,out+".fbx"),use_selection=True,object_types={"ARMATURE","MESH"},apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=bool(rig),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=True,bake_anim_simplify_factor=.2,mesh_smooth_type="FACE",use_tspace=False)
print("UKUR",out,"muka",len(src.data.polygons),"->",len(lo.data.polygons),"detik",round(time.time()-t0,1))
