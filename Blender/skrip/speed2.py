import bpy,sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cull
s=bpy.context.scene; e=s.eevee; s.render.resolution_percentage=33; e.taa_render_samples=8; e.use_raytracing=False; s.render.use_motion_blur=False; e.use_volumetric_shadows=False
c=bpy.data.objects["CAM_04_depan_van"]; s.camera=c; s.timeline_markers.clear(); cull.apply(s,c,[385,450,552]); s.render.image_settings.file_format="JPEG"
L=[o for o in s.objects if o.type=="LIGHT"]; print("UKUR lampu",[(l.type,sum(o.data==l for o in L),l.use_shadow,l.use_shadow_jitter,round(l.shadow_maximum_resolution,4)) for l in {o.data for o in L}],"skala",e.shadow_resolution_scale,"pool",e.shadow_pool_size,"ray",e.shadow_ray_count,e.shadow_step_count,flush=True)
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"renders","bayangan"); os.makedirs(out,exist_ok=True)
def go(tag,n=4):
    s.render.filepath=os.path.join(out,tag+"_"); s.frame_start,s.frame_end=440,439+n; t=time.time(); bpy.ops.render.render(animation=True); print("UKUR",tag,round((time.time()-t)/n,2),"s/frame",flush=True)
go("0panas",1); go("1asal")
for l in {o.data for o in L}: l.use_shadow_jitter=False
go("2tanpa_jitter")
for o in L:
    if o.data.type!="SUN": o.data.use_shadow=False
go("3matahari_saja")
e.shadow_resolution_scale=.25; go("4skala_025")
for l in {o.data for o in L}: l.shadow_maximum_resolution=.03
go("5res_3cm")
