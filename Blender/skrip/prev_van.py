import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib; from lib import *; import van
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
van.build(); use("L")
box("lantai",(30,30,.1),(0,0,-.05),mat("abu","#8d97a8",grunge=0))
su=bpy.data.lights.new("s","SUN"); su.energy=4; su.angle=.04; su.color=(1,.86,.72); o=link(bpy.data.objects.new("s",su)); o.rotation_euler=(.9,0,.6)
w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.22,.36,.75,1)
c=bpy.data.cameras.new("c"); co=link(bpy.data.objects.new("c",c)); s.camera=co; c.lens=60
try: s.render.engine="BLENDER_EEVEE_NEXT"
except TypeError as e: print(e)
s.eevee.taa_render_samples=24; s.eevee.use_raytracing=True; s.view_settings.view_transform="ACES"; s.view_settings.exposure=.6
s.render.resolution_x=800; s.render.resolution_y=600
for i,p in enumerate(((0,-6.5,1.3),(4.6,-4.6,1.9),(-4,-4.6,3.2))):
    co.location=p; co.rotation_euler=(Vector((0,0,1.0))-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(ROOT,"renders",f"van_{i}.png"); bpy.ops.render.render(write_still=True)
dg=bpy.context.evaluated_depsgraph_get(); print("TRIS",sum(len(i.object.data.loop_triangles) for i in dg.object_instances if i.object.type=="MESH" and not i.object.data.calc_loop_triangles()))
