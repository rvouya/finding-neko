"""Lembar cek rig: jalan, angkat tangan, duduk, kaget."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from chars2 import *
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; import lib; lib._col[0]=s.collection; A=person("A"); w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.6,.65,.7,1)
l=link(bpy.data.objects.new("l",bpy.data.lights.new("l","SUN"))); l.data.energy=2.5; l.rotation_euler=(.7,.5,.9); c=link(bpy.data.objects.new("c",bpy.data.cameras.new("c"))); s.camera=c; c.data.type="ORTHO"; c.data.ortho_scale=1.9
s.render.engine="BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples=8; s.view_settings.view_transform="Standard"; s.render.resolution_x=s.render.resolution_y=480
POSE=[dict(legL=-.45,legR=.45,kneeR=.8,armL=.45,armR=-.45,elbL=-.25,elbR=-.25),dict(armL=-2.0,elbL=-.3,armR=-.2),dict(legL=-1.3,legR=-1.3,kneeL=1.12,kneeR=1.12,armL=-.6,armR=-.6,elbL=-.55,elbR=-.55),dict(armL=-2.4,armR=-2.4,elbL=-.6,elbR=-.6,head=-.3)]
k=0
for p in POSE:
    for n in A:
        if n not in("root","mesh","mouth"): A[n].rotation_euler[1]=p.get(n,0)
    for an in (.6,-1.4): c.location=(4*math.cos(an),4*math.sin(an),1.2); c.rotation_euler=(Vector((0,0,.75))-c.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(ROOT,"renders",f"pose_{k}.png"); bpy.ops.render.render(write_still=True); k+=1
