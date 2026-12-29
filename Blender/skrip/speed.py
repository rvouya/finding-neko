import bpy,sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cull
s=bpy.context.scene; s.render.resolution_percentage=33; s.eevee.taa_render_samples=8; s.eevee.use_raytracing=False; s.render.use_motion_blur=False; s.eevee.use_volumetric_shadows=False; c=bpy.data.objects["CAM_04_depan_van"]; s.camera=c; s.timeline_markers.clear(); cull.apply(s,c,[385,450,552]); s.render.image_settings.file_format="JPEG"
t=time.time(); [s.frame_set(400+k) for k in range(6)]; print("UKUR frame_set",round((time.time()-t)/6,3),flush=True)
def go(tag,anim=False,n=5):
    s.render.filepath=os.path.join(bpy.app.tempdir,tag+"_"); s.frame_start,s.frame_end=400,400+n-1; t=time.time()
    if anim: bpy.ops.render.render(animation=True)
    else:
        for k in range(n): s.frame_set(400+k); bpy.ops.render.render(write_still=True)
    print("UKUR",tag,round((time.time()-t)/n,2),"s/frame",flush=True)
go("pemanasan",n=1); go("still"); go("anim",True); s.render.use_persistent_data=True; go("anim_persist",True)
bpy.data.objects["Kabut_Volume"].hide_render=True; go("tanpa_kabut",True); 
for i in bpy.data.images:
    if i.size[0]>=2048: i.scale(512,512)
go("tekstur_512",True); s.eevee.use_shadows=False; go("tanpa_bayangan",True)
