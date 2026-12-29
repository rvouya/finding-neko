"""Gambar diam PNG 1080p kualitas penuh, satu per shot. blender -b v3.blend -P png.py [-- 01,02,..]  (01a = plang dari dekat, 12a = kaget)"""
import bpy,sys,os,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import cull
want=sys.argv[sys.argv.index("--")+1].split(",") if "--" in sys.argv else None
s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100; s.eevee.taa_render_samples=48; s.render.image_settings.file_format="PNG"
out=os.path.join(os.path.dirname(H),"renders","png"); os.makedirs(out,exist_ok=True); AT={"01":.8,"02":.85,"06":.85,"12":.85,"11":.85,"09":.5}
for n,a,b in json.load(open(os.path.join(H,"shots.json"))):
  for tag,q in ({"01":[("a",.2)],"12":[("a",.54)]}.get(n[:2],[]))+[("",AT.get(n[:2],.35))]:
    if want and n[:2]+tag not in want: continue
    f=a+int((b-a)*q); c=bpy.data.objects["CAM_"+n]; s.camera=c; cull.apply(s,c,[f]); t=time.time(); s.frame_set(f); s.camera=c; s.render.filepath=os.path.join(out,n[:2]+tag+n[2:]+".png"); bpy.ops.render.render(write_still=True); print("PNG",n,"frame",f,round(time.time()-t,1),"s",flush=True)
