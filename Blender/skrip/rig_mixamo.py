"""tokoh_apose.blend + FBX Mixamo -> assets/model/tokoh_rig.blend: mesh detail penuh, bobot Mixamo, semua gerakan sebagai action M_*."""
import bpy,os,glob,math,numpy as np; from mathutils import Matrix,Vector; from mathutils.kdtree import KDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M=os.path.join(R,"assets","model")
bpy.ops.wm.open_mainfile(filepath=os.path.join(M,"tokoh_apose.blend")); s=bpy.context.scene; s.render.fps=24; o=bpy.data.objects["tokoh"]; arm=None
for f in sorted(glob.glob(os.path.join(M,"mixamo","*.fbx"))):
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); n=[x for x in bpy.data.objects if x not in old]; a=next(x for x in n if x.type=="ARMATURE"); m=next(x for x in n if x.type=="MESH")
    ac=a.animation_data.action; ac.name="M_"+os.path.splitext(os.path.basename(f))[0].replace(" ","_"); ac.use_fake_user=True
    if arm is None: arm,low=a,m
    else: [bpy.data.objects.remove(x,do_unlink=True) for x in n]
arm.name="rig_tokoh"; arm.animation_data.action=None
for b in arm.pose.bones: b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
o.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')); W=low.matrix_world; L=np.array([W@v.co for v in low.data.vertices]); H=np.array([v.co for v in o.data.vertices])
kd=KDTree(len(L)); [kd.insert(p,i) for i,p in enumerate(L)]; kd.balance(); g={x.index:x.name for x in low.vertex_groups}; w=np.zeros((len(L),len(g)))
for v in low.data.vertices:
    for q in v.groups: w[v.index,q.group]=q.weight
J=[kd.find_n(p,4) for p in H]; d=np.array([[x[2] for x in j] for j in J]); print("UKUR selisih pose: rata",d[:,0].mean().round(4),"maks",d[:,0].max().round(4)); assert d[:,0].mean()<.01,"pose diam Mixamo beda dari mesh"
I=np.array([[x[1] for x in j] for j in J]); k=1/np.maximum(d,1e-5); k/=k.sum(1,keepdims=True); hw=(w[I]*k[...,None]).sum(1); hw/=hw.sum(1,keepdims=True); o.vertex_groups.clear()
for gi,name in g.items():
    vg=o.vertex_groups.new(name=name); q=np.round(hw[:,gi]*200).astype(int)
    for z in np.unique(q[q>0]): vg.add(np.nonzero(q==z)[0].tolist(),z/200,"REPLACE")
bpy.data.objects.remove(low,do_unlink=True); md=o.modifiers.new("Rig","ARMATURE"); md.object=arm
for x in list(bpy.data.objects):
    if x not in(o,arm): bpy.data.objects.remove(x,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(M,"tokoh_rig.blend")); A=sorted(a.name for a in bpy.data.actions if a.name.startswith("M_")); print("UKUR gerakan",A)
# lembar cek: gerakan yang diminta (-- nama,nama), 8 saat, plus jalur pinggul
import sys; want=sys.argv[sys.argv.index("--")+1].split(",") if "--" in sys.argv else A
s.render.engine="BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples=8; s.view_settings.view_transform="Standard"; s.render.resolution_x=s.render.resolution_y=300; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.7,.75,.8,1); l=bpy.data.objects.new("l",bpy.data.lights.new("l","SUN")); s.collection.objects.link(l); l.data.energy=2.5; l.rotation_euler=(.8,.3,.4); c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera=c; c.data.type="ORTHO"; c.data.ortho_scale=1.7; i=0
for f in glob.glob(os.path.join(R,"renders","gerak_*.png")): os.remove(f)
for n in want:
    ac=bpy.data.actions[n]; arm.animation_data.action=ac; arm.animation_data.action_slot=ac.slots[0]; f0,f1=ac.frame_range; L=[]
    for q in range(8):
        f=int(f0+q/7*(f1-f0)); s.frame_set(f); B=arm.pose.bones; M=arm.matrix_world; p=M@B["mixamorig:Hips"].head; fw=(M@B["mixamorig:Hips"].matrix).to_3x3()@(M@B["mixamorig:Hips"].bone.matrix_local).to_3x3().inverted()@Vector((0,-1,0)); L.append((f,round(p.x,2),round(p.y,2),round(p.z,2),"hadap",round(math.degrees(math.atan2(fw.x,-fw.y))))); c.location=(p.x+2.2,p.y-3.2,1.5); c.rotation_euler=(Vector((p.x,p.y,.68))-c.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(R,"renders",f"gerak_{i:02d}.png"); bpy.ops.render.render(write_still=True); i+=1
    print("UKUR",n,(f0,f1),L)
