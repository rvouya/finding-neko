import bpy,sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cull, numpy as np
s=bpy.context.scene; s.render.resolution_percentage=50; s.frame_set(550); T={}
def rend(tag):
    s.render.filepath=os.path.join(bpy.app.tempdir,tag+".png"); t=time.time(); bpy.ops.render.render(write_still=True); print("BENCH",c,tag,round(time.time()-t,2),"s",flush=True); i=bpy.data.images.load(s.render.filepath); a=np.empty(len(i.pixels),"f"); i.pixels.foreach_get(a); return a
for c in ("CAM_B_toko","CAM_E_sawah"):
    s.camera=bpy.data.objects[c]; rend("panas"); a=rend("tanpa"); a2=rend("tanpa_ulang"); A,n=cull.apply(s,s.camera,[550]); rend("panas2"); b=rend("culled"); print("BENCH",c,"frustum",n[0],"occlusion",n[1],"| beda piksel culled",round(float(abs(a-b).mean()*255),3),"maks",round(float(abs(a-b).max()*255)),"| derau dasar",round(float(abs(a-a2).mean()*255),3),flush=True)
    for o in s.objects: o.hide_render=False if o.instance_type=="COLLECTION" else o.hide_render
