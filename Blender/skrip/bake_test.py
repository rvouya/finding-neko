import bpy,os,sys,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cull
from mathutils import Vector
s=bpy.context.scene; s.render.resolution_percentage=50; s.frame_set(550); c=bpy.data.objects["CAM_B_toko"]; s.camera=c; cull.apply(s,c,[550])
def r(n): s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),"renders",n); t=time.time(); bpy.ops.render.render(write_still=True); print("BAKE render",n,round(time.time()-t,1),flush=True)
r("bake_sebelum.png")
p=bpy.data.lightprobes.new("GI","VOLUME"); o=bpy.data.objects.new("GI",p); s.collection.objects.link(o); o.location=(71,1.5,4); o.scale=(17,7.5,4.4); p.resolution_x,p.resolution_y,p.resolution_z=20,9,6; p.bake_samples=512; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.context.view_layer.update()
t=time.time()
try: print("BAKE hasil",bpy.ops.object.lightprobe_cache_bake(subset="ACTIVE"),round(time.time()-t,1),"s",flush=True)
except Exception as e: print("BAKE GAGAL",e,flush=True)
r("bake_sesudah.png")
import numpy as np
A=[]
for n in ("bake_sebelum.png","bake_sesudah.png"): i=bpy.data.images.load(os.path.join(os.path.dirname(bpy.data.filepath),"renders",n)); a=np.empty(len(i.pixels),"f"); i.pixels.foreach_get(a); A.append(a)
print("BAKE beda rata2",round(float(abs(A[0]-A[1]).mean()*255),2),flush=True)
for o in s.objects:
    if o.instance_type=="COLLECTION": o.hide_render=False
for n,f,x in (("CAM_A_laut",350,53),("CAM_D_kuil",950,116),("CAM_E_sawah",1150,160),("CAM_Z_atas",300,60)):
    s.camera=bpy.data.objects[n]; s.frame_set(f); bpy.data.objects["VAN_root"].location.x=x; bpy.context.view_layer.update()
    if n!="CAM_Z_atas": cull.apply(s,s.camera,[f])
    else:
        for o in s.objects: o.hide_render=False if o.instance_type=="COLLECTION" else o.hide_render
    r("v2_"+n+".png")
