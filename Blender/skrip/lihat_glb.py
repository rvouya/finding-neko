import bpy,sys,os,math
from mathutils import Vector
f,out=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); s=bpy.context.scene
o=[o for o in s.objects if o.type=="MESH"]; P=[x.matrix_world@v.co for x in o for v in x.data.vertices]; a=Vector([min(p[i] for p in P) for i in range(3)]); b=Vector([max(p[i] for p in P) for i in range(3)]); print("GLB",[(x.name,len(x.data.vertices),len(x.data.polygons)) for x in o],[round(v,3) for v in (*a,*b)])
s.render.engine="BLENDER_WORKBENCH"; s.display.shading.light="STUDIO"; s.display.shading.show_cavity=True; s.display.shading.cavity_type="BOTH"; s.render.resolution_x=s.render.resolution_y=640; c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera=c; c.data.type="ORTHO"; m=(a+b)/2; c.data.ortho_scale=max(b-a)*1.08; F=[]
for k,an in enumerate((0,90,180,270)):
    q=math.radians(an); c.location=m+Vector((math.sin(q),-math.cos(q),0))*5; c.rotation_euler=(math.pi/2,0,q); s.render.filepath=f"{out}_{k}.png"; bpy.ops.render.render(write_still=True)
