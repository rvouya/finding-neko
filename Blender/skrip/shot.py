"""blender -b v3.blend -P shot.py -- <pct> <step> <samples> <outdir> shot[,shot..]|all [mid]"""
import bpy,sys,os,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import cull
a=sys.argv[sys.argv.index("--")+1:]; s=bpy.context.scene; s.render.resolution_percentage=int(a[0]); step=int(a[1]); s.eevee.taa_render_samples=int(a[2]); out=os.path.join(os.path.dirname(H),"renders",a[3]); mid=len(a)>5; os.makedirs(out,exist_ok=True)
s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=92
if mid==False and int(a[2])<=8: s.eevee.use_raytracing=False; s.eevee.use_volumetric_shadows=False; s.render.use_motion_blur=False; s.eevee.shadow_resolution_scale=.25   # hanya pratinjau
for n,f0,f1 in json.load(open(os.path.join(H,"shots.json"))):
    if a[4]!="all" and n[:2] not in a[4].split(","): continue
    c=bpy.data.objects["CAM_"+n]; s.camera=c; S=[f0+(f1-f0)*k//6 for k in range(7)]; cull.apply(s,c,S); t=time.time()
    fr=[f0+(f1-f0)*q//100 for q in (30,85)] if mid else [f for f in range(f0,f1+1) if (f-1)%step==0]
    if not mid:   # sekali jalan per shot: scene tidak dimuat ulang tiap frame; frame yang sudah ada dilewati
        s.frame_start,s.frame_end,s.frame_step=fr[0],fr[-1],step; s.render.use_overwrite=False; s.render.filepath=os.path.join(out,"f_"); bpy.ops.render.render(animation=True); print("SHOT",n,len(fr),"frame",round(time.time()-t,1),"s",flush=True); continue
    for f in fr:
        p=os.path.join(out,f"{n}_{f:04d}.jpg")
        s.frame_set(f); s.camera=c; s.render.filepath=p; bpy.ops.render.render(write_still=True)
    print("SHOT",n,len(fr),"frame",round(time.time()-t,1),"s",flush=True)
